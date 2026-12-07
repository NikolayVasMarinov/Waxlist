from django.db import models
from django.urls import reverse
from django.utils.text import slugify

from core.validators import validate_slug
from django.conf import settings

UserModel = settings.AUTH_USER_MODEL

# Create your models here.
class Artist(models.Model):
    name = models.CharField(
        max_length=100,
        unique=True,
    )
    slug = models.SlugField(
        max_length=100,
        unique=True,
        editable=False,
    )
    country = models.CharField(
        max_length=100,
    )
    bio = models.TextField(
        blank=True,
    )
    created_by = models.ForeignKey(
        UserModel,
        on_delete=models.PROTECT,
        related_name="artists",
    )

    created_at = models.DateTimeField(auto_now_add=True,)
    updated_at = models.DateTimeField(auto_now=True,)

    def save(self, *args, **kwargs):
        self.slug = slugify(f"{self.name}")
        super().save(*args, **kwargs)

    def clean(self):
        super().clean()

        validate_slug(self.name, Artist, self.pk)

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse("catalog:artist_detail", kwargs={"pk": self.pk})

class Genre(models.Model):
    name = models.CharField(
        max_length=100,
        unique=True,
    )
    slug = models.SlugField(
        max_length=100,
        unique=True,
        editable=False,
    )

    created_at = models.DateTimeField(auto_now_add=True,)
    updated_at = models.DateTimeField(auto_now=True,)

    def save(self, *args, **kwargs):
        self.slug = slugify(f"{self.name}")
        super().save(*args, **kwargs)

    def clean(self):
        super().clean()

        validate_slug(self.name, Genre, self.pk)

    def __str__(self):
        return self.name

class Label(models.Model):
    name = models.CharField(
        max_length=100,
        unique=True,
    )
    country = models.CharField(
        max_length=100,
    )

    created_at = models.DateTimeField(auto_now_add=True,)
    updated_at = models.DateTimeField(auto_now=True,)

    def __str__(self):
        return self.name