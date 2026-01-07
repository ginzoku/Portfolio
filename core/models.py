from django.db import models
from django.conf import settings
from django.contrib.contenttypes.models import ContentType
from django.contrib.contenttypes.fields import GenericForeignKey, GenericRelation


class Post(models.Model):
    title = models.CharField(max_length=200)
    slug = models.SlugField(max_length=200, unique=True)
    body = models.TextField(blank=True)
    image = models.ImageField(upload_to='posts/', blank=True, null=True)
    author = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL)
    tags = models.ManyToManyField('Tag', blank=True)
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['created']

    def __str__(self):
        return self.title


class Tag(models.Model):
    name = models.CharField(max_length=50, unique=True)

    def __str__(self):
        return self.name


class Portfolio(models.Model):
    title = models.CharField(max_length=200)
    image = models.ImageField(upload_to='portfolio/', blank=True, null=True)
    summary = models.TextField(blank=True)
    created = models.DateTimeField(auto_now_add=True)
    links = GenericRelation('ExternalLink', related_query_name='portfolio')

    class Meta:
        ordering = ['-created']
        verbose_name = 'ポートフォリオ'
        verbose_name_plural = 'ポートフォリオ'

    def __str__(self):
        return self.title


class Work(models.Model):
    title = models.CharField(max_length=200)
    image = models.ImageField(upload_to='works/', blank=True, null=True)
    summary = models.TextField(blank=True)
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created']
        verbose_name = '制作実績'
        verbose_name_plural = '制作実績'

    def __str__(self):
        return self.title


class Profile(models.Model):
    name = models.CharField('名前', max_length=150, blank=True)
    bio = models.TextField('自己紹介', blank=True)
    avatar = models.ImageField('アバター', upload_to='avatars/', blank=True, null=True)
    updated = models.DateTimeField(auto_now=True)
    links = GenericRelation('ExternalLink', related_query_name='profile')

    class Meta:
        verbose_name = 'プロフィール'
        verbose_name_plural = 'プロフィール'

    def __str__(self):
        return self.name or 'プロフィール'


class Doujinshi(models.Model):
    title = models.CharField('タイトル', max_length=200)
    cover = models.ImageField('表紙画像', upload_to='doujin/', blank=True, null=True)
    summary = models.TextField('説明', blank=True)
    created = models.DateTimeField(auto_now_add=True)
    links = GenericRelation('ExternalLink', related_query_name='doujin')

    class Meta:
        verbose_name = '同人誌'
        verbose_name_plural = '同人誌'
        ordering = ['-created']

    def __str__(self):
        return self.title


class ExternalLink(models.Model):
    """汎用外部リンク：任意のモデル（Portfolio / Doujinshi など）に複数追加できる"""
    title = models.CharField('ボタンテキスト', max_length=120)
    url = models.URLField('URL', max_length=800)
    created = models.DateTimeField(auto_now_add=True)
    position = models.PositiveIntegerField('順序', default=0)

    # Generic FK
    content_type = models.ForeignKey(ContentType, on_delete=models.CASCADE)
    object_id = models.PositiveIntegerField()
    content_object = GenericForeignKey('content_type', 'object_id')

    class Meta:
        ordering = ['position', '-created']

    def __str__(self):
        return f"{self.title} -> {self.url}"
