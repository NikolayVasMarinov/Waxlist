from decimal import Decimal

from django import template
from django.utils import timezone

from listings.models import Listing

register = template.Library()

CONDITION_MAPPING = {
    Listing.ConditionChoices.MINT: "condition-mint",
    Listing.ConditionChoices.NEAR_MINT: "condition-near-mint",
    Listing.ConditionChoices.VERY_GOOD_PLUS: "condition-vg-plus",
    Listing.ConditionChoices.VERY_GOOD: "condition-vg",
    Listing.ConditionChoices.GOOD: "condition-good",
    Listing.ConditionChoices.FAIR: "condition-fair",
    Listing.ConditionChoices.POOR: "condition-poor",
}

STATUS_MAPPING = {
    Listing.StatusChoices.ACTIVE: "status-active",
    Listing.StatusChoices.SOLD: "status-sold",
    Listing.StatusChoices.HIDDEN: "status-hidden",
}

@register.filter
def condition_class(value):
    return CONDITION_MAPPING.get(value, "condition-unknown")

@register.filter
def format_price(value):
    if isinstance(value, Decimal):
        return f"€{value:,.2f}"
    return ""

@register.filter
def release_age(year):
    if not isinstance(year, int):
        return ""

    current_year = timezone.localdate().year
    diff = current_year - year

    if diff >= 0:
        if diff == 0:
            return "Released this year"
        if diff == 1:
            return "1 year old"
        return f"{diff} years old"
    return ""

@register.filter
def release_decade(year):
    if isinstance(year, int):
        return f"{year // 10 * 10}s"
    return ""

@register.filter
def status_class(value):
    return STATUS_MAPPING.get(value, "status-unknown")

@register.filter
def initials(username):
    if not isinstance(username, str):
        return "?"

    username = username.strip()
    username = username.replace("_", " ").replace("-", " ").split()

    if not username:
        return "?"

    first_word = username[0]

    if username[1:]:
        return first_word[0].upper() + username[1][0].upper()
    return first_word[0].upper()


@register.filter
def condition_score(value):
    values = Listing.ConditionChoices.values
    if value in values:
        condition_index = values.index(value)
        num_conditions = len(values)
        return num_conditions - condition_index
    return 0