from datetime import timedelta
from unittest import TestCase

from django.contrib.sessions.models import Session
from django.core import mail
from django.utils import timezone

from inquiries.tasks import send_inquiry_notification
from core.tasks import cleanup_expired_sessions

from testutils.helpers import make_collector, make_user, make_inquiry, make_listing, make_artist, make_genre, \
    make_seller


class InquiryTaskTests(TestCase):
    def setUp(self):
        self.collector = make_collector(username="task collector", email="task.collector@example.com")
        self.seller = make_seller(username="task seller", email="task.seller@example.com")
        self.listing = make_listing(seller=self.seller, artist=make_artist(seller=self.seller), genre=make_genre())

    def test_send_inquiry_notification(self):
        inquiry = make_inquiry(sender=self.collector, listing=self.listing)
        send_inquiry_notification.delay(inquiry.pk)

        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].recipients(), [self.seller.email])

    def test_cleanup_expired_sessions(self):
        expired = Session.objects.create(
            session_key="expired_session",
            session_data="",
            expire_date=timezone.now() - timedelta(days=1)
        )
        active = Session.objects.create(
            session_key="active_session",
            session_data="",
            expire_date=timezone.now() + timedelta(days=1)
        )
        cleanup_expired_sessions.delay()

        self.assertEqual(Session.objects.count(), 1)
        self.assertTrue(Session.objects.filter(session_key="active_session").exists())
        self.assertFalse(Session.objects.filter(session_key="expired_session").exists())

