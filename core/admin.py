from django.contrib import admin
from django.contrib.contenttypes.admin import GenericTabularInline
from .models import Post


@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ('title', 'slug', 'created')
    prepopulated_fields = {'slug': ('title',)}

from .models import Portfolio


@admin.register(Portfolio)
class PortfolioAdmin(admin.ModelAdmin):
    list_display = ('title', 'created')
    search_fields = ('title', 'summary')
    exclude = ('link',)
    inlines = ()
    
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
    # ExternalLink inline will be attached below (after its declaration)

from .models import Doujinshi


@admin.register(Doujinshi)
class DoujinshiAdmin(admin.ModelAdmin):
    list_display = ('title', 'created')
    search_fields = ('title', 'summary')
    exclude = ('link',)

from .models import ExternalLink


class ExternalLinkInline(GenericTabularInline):
    model = ExternalLink
    extra = 1
    ct_field = 'content_type'
    ct_fk_field = 'object_id'
    fields = ('title', 'url', 'position')
    ordering = ('position',)

# attach inlines to Portfolio and Doujinshi admins
PortfolioAdmin.inlines = (ExternalLinkInline,)
DoujinshiAdmin.inlines = (ExternalLinkInline,)
ProfileAdmin.inlines = (ExternalLinkInline,)
