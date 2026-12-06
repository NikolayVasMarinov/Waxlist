from django import template

from inquiries.models import Inquiry

register = template.Library()


@register.simple_tag
def unread_inquiry_count(user):
    if not user.is_authenticated:
        return 0

    return (
        Inquiry.objects
        .filter(listing__seller=user, is_read=False)
        .count())