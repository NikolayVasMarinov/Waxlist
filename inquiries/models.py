from django.core.validators import MaxLengthValidator
from django.db import models

from django.conf import settings

UserModel = settings.AUTH_USER_MODEL

# Create your models here.
class InquiryQuerySet(models.QuerySet):
    def sent_by(self, user):
        return self.filter(sender=user)

    def received_by(self, user):
        return self.filter(listing__seller=user)

    def unread(self):
        return self.filter(is_read=False)

class Inquiry(models.Model):
    message = models.TextField(
        validators=[MaxLengthValidator(250)],
        error_messages={
            "max_length": "Message must be at most 250 characters long",
        }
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

    objects = InquiryQuerySet.as_manager()

    def __str__(self) -> str:
        return f"{self.sender} - {self.listing}"

    class Meta:
        ordering = ['-created_at']
