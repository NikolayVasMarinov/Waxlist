from celery import shared_task
from django.core.management import call_command
import logging

logger = logging.getLogger(__name__)

@shared_task
def cleanup_expired_sessions():
    call_command("clearsessions")

    logger.info("Expired sessions cleaned up.")