from django.contrib.auth import get_user_model
from django.core.validators import MaxLengthValidator
from django.db import models

UserModel = get_user_model()

# Create your models here.
class Inquiry(models.Model):
    message = models.TextField(
        validators=[MaxLengthValidator(250)]
    )
    is_read = models.BooleanField(default=False)

    listing = models.ForeignKey(
        "listings.Listing",
        on_delete=models.CASCADE,
        related_name='inquiries'
    )
    sender = models.ForeignKey(
        UserModel,
        on_delete=models.CASCADE,
        related_name='inquiries'
    )

    created_at = models.DateTimeField(auto_now_add=True)
