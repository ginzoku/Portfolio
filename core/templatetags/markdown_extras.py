from django import template
from django.utils.safestring import mark_safe
import markdown
import bleach

register = template.Library()


@register.filter(is_safe=True)
def markdownify(text):
    """Render text as Markdown and sanitize the resulting HTML with bleach.

    This protects against XSS while allowing common formatting and codehilite classes.
    """
    if text is None:
        return ''

    # Convert Markdown to HTML (allow extra features and code highlighting classes)
    html = markdown.markdown(text, extensions=['extra', 'codehilite'])

    # Allow a safe set of tags and attributes, including class on code/span for highlighing
    allowed_tags = list(bleach.sanitizer.ALLOWED_TAGS) + [
        'p', 'pre', 'code', 'img', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'br', 'hr', 'span', 'div'
    ]
    allowed_attrs = dict(bleach.sanitizer.ALLOWED_ATTRIBUTES)
    allowed_attrs.update({
        'a': ['href', 'title', 'rel', 'target'],
        'img': ['src', 'alt', 'title'],
        'code': ['class'],
        'span': ['class'],
        '*': ['class'],
    })

    cleaned = bleach.clean(
        html,
        tags=allowed_tags,
        attributes=allowed_attrs,
        protocols=['http', 'https', 'mailto'],
        strip=True,
    )

    # Convert URLs into links and add rel/nofollow where appropriate
    linked = bleach.linkify(cleaned)
    return mark_safe(linked)
