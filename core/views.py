from django.shortcuts import render, get_object_or_404, redirect
from django.utils.text import slugify
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden
from django.db import models
import json
from .models import Post


def post_list(request):
    qs = Post.objects.order_by('-created')
    q = request.GET.get('q', '').strip()
    tag = request.GET.get('tag', '').strip()
    if q:
        qs = qs.filter(models.Q(title__icontains=q) | models.Q(body__icontains=q))
    if tag:
        qs = qs.filter(tags__name=tag)

    post_list = qs
    paginator = Paginator(post_list, 5)  # 5件ずつ表示
    page = request.GET.get('page')
    try:
        posts = paginator.page(page)
    except PageNotAnInteger:
        posts = paginator.page(1)
    except EmptyPage:
        posts = paginator.page(paginator.num_pages)

    # gather tag list for sidebar
    from .models import Tag
    tags = Tag.objects.order_by('name')
    return render(request, 'core/post_list.html', {'posts': posts, 'page_obj': posts, 'paginator': paginator, 'tags': tags, 'q': q, 'active_tag': tag})


def index(request):
    # Profile + portfolio items (Portfolio) and works (Work) from DB
    from .models import Portfolio, Work, Profile
    # profile: use first Profile entry if exists
    profile_obj = Profile.objects.first()
    if profile_obj:
        avatar = profile_obj.avatar.url if profile_obj.avatar else ''
        # collect profile links
        profile_links = []
        for l in profile_obj.links.all():
            profile_links.append({'title': l.title, 'url': l.url})
        profile = {'name': profile_obj.name or 'あなたの名前', 'bio': profile_obj.bio or 'ここに簡単なプロフィール文を入れてください。', 'avatar': avatar, 'links': profile_links}
    else:
        profile = {'name': 'あなたの名前', 'bio': 'ここに簡単なプロフィール文を入れてください。', 'avatar': 'https://via.placeholder.com/160?text=Avatar', 'links': []}

    portfolio_qs = Portfolio.objects.order_by('-created')[:8]
    portfolio_items = []
    if portfolio_qs.exists():
        for p in portfolio_qs:
            img = p.image.url if p.image else ''
            # build links JSON from ExternalLink inlines
            links = []
            for l in p.links.all():
                links.append({'title': l.title, 'url': l.url})
            links_json = json.dumps(links, ensure_ascii=False)
            portfolio_items.append({'title': p.title, 'image': img, 'summary': p.summary, 'links': links_json})
    else:
        portfolio_items = [
            {'title': '作品 A', 'image': 'https://via.placeholder.com/600x400?text=作品+A'},
            {'title': '作品 B', 'image': 'https://via.placeholder.com/600x400?text=作品+B'},
            {'title': '作品 C', 'image': 'https://via.placeholder.com/600x400?text=作品+C'},
            {'title': '作品 D', 'image': 'https://via.placeholder.com/600x400?text=作品+D'},
        ]

    works_qs = Work.objects.order_by('-created')[:4]
    works = []
    if works_qs.exists():
        for w in works_qs:
            img = w.image.url if w.image else ''
            works.append({'title': w.title, 'image': img, 'summary': w.summary})
    else:
        works = portfolio_items[:4]
    # 同人誌（Doujinshi）を取得
    from .models import Doujinshi
    doujin_qs = Doujinshi.objects.order_by('-created')
    doujins = []
    if doujin_qs.exists():
        for d in doujin_qs:
            img = d.cover.url if d.cover else ''
            links = []
            for l in d.links.all():
                links.append({'title': l.title, 'url': l.url})
            links_json = json.dumps(links, ensure_ascii=False)
            doujins.append({'title': d.title, 'cover': img, 'summary': d.summary, 'links': links_json})
    else:
        doujins = []
    return render(request, 'core/index.html', {'profile': profile, 'portfolio_items': portfolio_items, 'works': works, 'doujins': doujins})


def post_detail(request, slug):
    post = get_object_or_404(Post, slug=slug)
    return render(request, 'core/post_detail.html', {'post': post})


@login_required
def post_create(request):
    if request.method == 'POST':
        title = request.POST.get('title', '').strip()
        body = request.POST.get('body', '').strip()
        image = request.FILES.get('image')
        if title:
            base_slug = slugify(title) or 'post'
            slug = base_slug
            counter = 1
            while Post.objects.filter(slug=slug).exists():
                slug = f"{base_slug}-{counter}"
                counter += 1
            post = Post.objects.create(title=title, slug=slug, body=body, author=request.user)
            if image:
                post.image = image
                post.save()
            # tags (comma-separated)
            tags_raw = request.POST.get('tags', '').strip()
            if tags_raw:
                names = [t.strip() for t in tags_raw.split(',') if t.strip()]
                for name in names:
                    tag_obj, _ = post.tags.model.objects.get_or_create(name=name)
                    post.tags.add(tag_obj)
            return redirect('post_detail', slug=post.slug)
    return render(request, 'core/post_form.html')


def post_edit(request, slug):
    post = get_object_or_404(Post, slug=slug)
    if not request.user.is_authenticated:
        return redirect('login')

    # only author or staff can edit
    if post.author and post.author != request.user and not request.user.is_staff:
        return HttpResponseForbidden('編集する権限がありません')

    if request.method == 'POST':
        title = request.POST.get('title', '').strip()
        body = request.POST.get('body', '').strip()
        image = request.FILES.get('image')
        if title:
            # update slug only if title changed
            if title != post.title:
                base_slug = slugify(title) or 'post'
                new_slug = base_slug
                counter = 1
                while Post.objects.filter(slug=new_slug).exclude(pk=post.pk).exists():
                    new_slug = f"{base_slug}-{counter}"
                    counter += 1
                post.slug = new_slug
            post.title = title
            post.body = body
            if image:
                post.image = image
            # handle tags update
            tags_raw = request.POST.get('tags', '').strip()
            if tags_raw:
                names = [t.strip() for t in tags_raw.split(',') if t.strip()]
                post.tags.clear()
                for name in names:
                    tag_obj, _ = post.tags.model.objects.get_or_create(name=name)
                    post.tags.add(tag_obj)
            else:
                # clear tags if empty input
                post.tags.clear()
            post.save()
            return redirect('post_detail', slug=post.slug)
    return render(request, 'core/post_form.html', {'post': post})


def post_delete(request, slug):
    post = get_object_or_404(Post, slug=slug)
    if not request.user.is_authenticated:
        return redirect('login')

    # only author or staff can delete
    if post.author and post.author != request.user and not request.user.is_staff:
        return HttpResponseForbidden('削除する権限がありません')

    if request.method == 'POST':
        post.delete()
        return redirect('post_list')
    return render(request, 'core/post_confirm_delete.html', {'post': post})
