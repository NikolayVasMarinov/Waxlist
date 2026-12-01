from django.contrib import admin

from .models import Artist, Genre, Label


# Register your models here.
@admin.register(Artist)
class ArtistAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "country",
        "created_by",
        "created_at",
    )

    list_filter = (
        "country",
        "created_at",
    )

    search_fields = (
        "name",
        "country",
        "created_by__username",
    )

    readonly_fields = (
        "slug",
        "created_at",
        "updated_at",
    )

    ordering = ("name",)
    list_per_page = 20


@admin.register(Genre)
class GenreAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "slug",
        "created_at",
    )

    search_fields = ("name",)

    readonly_fields = (
        "slug",
        "created_at",
        "updated_at",
    )

    ordering = ("name",)
    list_per_page = 20


@admin.register(Label)
class LabelAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "country",
        "created_at",
    )

    list_filter = (
        "country",
        "created_at",
    )

    search_fields = (
        "name",
        "country",
    )

    readonly_fields = (
        "created_at",
        "updated_at",
    )

    ordering = ("name",)
    list_per_page = 25