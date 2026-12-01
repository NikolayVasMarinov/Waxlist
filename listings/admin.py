from django.contrib import admin

from listings.models import Listing


# Register your models here.
@admin.register(Listing)
class ListingAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "artist",
        "seller",
        "price",
        "media_condition",
        "sleeve_condition",
        "status",
        "release_year",
        "created_at",
    )

    list_filter = (
        "status",
        "media_condition",
        "sleeve_condition",
        "release_year",
        "pressing_country",
    )

    search_fields = (
        "title",
        "artist__name",
        "seller__username",
        "catalogue_number",
    )

    ordering = ("-created_at",)

    readonly_fields = (
        "created_at",
        "updated_at",
    )

    filter_horizontal = (
        "genres",
    )

    list_per_page = 25

