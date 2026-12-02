from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils.functional import cached_property


# Create your models here.
class AppUser(AbstractUser):
    email = models.EmailField(unique=True)
    avatar = models.ImageField(upload_to="avatars/", blank=True)
    bio = models.TextField(blank=True)
    city = models.CharField(max_length=50, blank=True)
    country = models.CharField(max_length=50, blank=True)

    @cached_property
    def is_seller(self):
        return self.groups.filter(name="Seller").exists()

    def __str__(self):
        return self.username