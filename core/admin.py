from django.contrib import admin
from .models import Post


@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ('title', 'slug', 'created')
    prepopulated_fields = {'slug': ('title',)}

from .models import Portfolio


@admin.register(Portfolio)
class PortfolioAdmin(admin.ModelAdmin):
    list_display = ('title', 'created', 'link')
    search_fields = ('title', 'summary')
    
from .models import Work


@admin.register(Work)
class WorkAdmin(admin.ModelAdmin):
    list_display = ('title', 'created')
    search_fields = ('title', 'summary')

from .models import Profile


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ('__str__', 'updated')
    readonly_fields = ('updated',)

from .models import Doujinshi


@admin.register(Doujinshi)
class DoujinshiAdmin(admin.ModelAdmin):
    list_display = ('title', 'created', 'link')
    search_fields = ('title', 'summary')
