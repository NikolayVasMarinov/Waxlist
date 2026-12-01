from django.contrib import admin

from inquiries.models import Inquiry


# Register your models here.
@admin.register(Inquiry)
class InquiryAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "listing",
        "sender",
        "is_read",
        "created_at",
    )

    list_filter = (
        "is_read",
        "created_at",
    )

    search_fields = (
        "message",
        "listing__title",
        "sender__username",
    )

    ordering = ("-created_at",)

    readonly_fields = ("created_at",)

    list_editable = ("is_read",)

    list_per_page = 30