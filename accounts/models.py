from django.contrib.auth.models import AbstractUser
from django.core.validators import FileExtensionValidator
from django.db import models
from django.urls import reverse_lazy
from django.utils.functional import cached_property

from core.validators import validate_file_size


# Create your models here.
class AppUser(AbstractUser):
    email = models.EmailField(unique=True)
    avatar = models.ImageField(
        upload_to="avatars/",
        blank=True,
        validators=[
            FileExtensionValidator(
                allowed_extensions=["jpg", "jpeg", "png", "webp"],
                message="Avatar must have a JPG, JPEG, PNG, or WEBP extension",
            ),
            validate_file_size
        ]
    )
    bio = models.TextField(blank=True)
    city = models.CharField(max_length=50, blank=True)
    country = models.CharField(max_length=50, blank=True)

    @cached_property
    def is_seller(self):
        return self.groups.filter(name="Seller").exists()

    def __str__(self):
        return self.username

    def get_absolute_url(self):
        return reverse_lazy("accounts:detail", kwargs={"username": self.username})