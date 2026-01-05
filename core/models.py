from django.db import models
from django.conf import settings


class Post(models.Model):
    title = models.CharField(max_length=200)
    slug = models.SlugField(max_length=200, unique=True)
    body = models.TextField(blank=True)
    image = models.ImageField(upload_to='posts/', blank=True, null=True)
    author = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL)
    tags = models.ManyToManyField('Tag', blank=True)
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created']

    def __str__(self):
        return self.title


class Tag(models.Model):
    name = models.CharField(max_length=50, unique=True)

    def __str__(self):
        return self.name


class Portfolio(models.Model):
    title = models.CharField(max_length=200)
    image = models.ImageField(upload_to='portfolio/', blank=True, null=True)
    link = models.URLField('外部リンク', max_length=500, blank=True)
    summary = models.TextField(blank=True)
    created = models.DateTimeField(auto_now_add=True)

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

    class Meta:
        verbose_name = 'プロフィール'
        verbose_name_plural = 'プロフィール'

    def __str__(self):
        return self.name or 'プロフィール'


class Doujinshi(models.Model):
    title = models.CharField('タイトル', max_length=200)
    cover = models.ImageField('表紙画像', upload_to='doujin/', blank=True, null=True)
    link = models.URLField('外部リンク', max_length=500, blank=True)
    summary = models.TextField('説明', blank=True)
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = '同人誌'
        verbose_name_plural = '同人誌'
        ordering = ['-created']

    def __str__(self):
        return self.title
