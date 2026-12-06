from smtplib import SMTPException

from celery import shared_task
from django.conf import settings
from django.core.mail import send_mail

from inquiries.models import Inquiry


@shared_task(bind=True, max_retries=3)
def send_inquiry_notification(self, inquiry_pk):
    try:
        inquiry = Inquiry.objects.select_related(
            "sender",
            "listing",
            "listing__seller"
        ).get(pk=inquiry_pk)

    except Inquiry.DoesNotExist:
        return

    seller_email = inquiry.listing.seller.email

    if not seller_email:
        return

    try:
        send_mail(
            subject=f"New inquiry about {inquiry.listing.title}",
            message=(
                f"You received a new inquiry from "
                f"{inquiry.sender.username}.\n\n"
                f"Listing: {inquiry.listing.title}\n\n"
                f"Message: \n{inquiry.message}"
            ),
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[seller_email],
        )
    except (SMTPException, OSError) as e:
        raise self.retry(exc=e, countdown=60)