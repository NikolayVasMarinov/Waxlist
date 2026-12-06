from django.test import TestCase
from django.urls import reverse

from inquiries.models import Inquiry
from listings.models import Listing
from testutils.helpers import make_user, make_collector, make_seller, make_inquiry, make_listing, make_genre, \
    make_artist


class InquiryTests(TestCase):
    def setUp(self):
        self.user = make_user()
        self.collector = make_collector()
        self.seller = make_seller()
        self.listing = make_listing(seller=self.seller, genre=make_genre(), artist = make_artist(seller=self.seller))

    def test_anonymous_cannot_create_inquiry(self):
        response = self.client.get(reverse("inquiries:create", kwargs={"listing_pk": self.listing.pk}))

        self.assertRedirects(response, reverse("accounts:login") + "?next=" + reverse("inquiries:create", kwargs={"listing_pk": self.listing.pk}))

    def test_collector_creates_valid_inquiry(self):
        self.client.force_login(self.collector)
        response = self.client.post(reverse("inquiries:create", kwargs={"listing_pk": self.listing.pk}), data={"message": "Test message"})

        self.assertRedirects(response, reverse("listings:detail", kwargs={"pk": self.listing.pk}))
        self.assertTrue(Inquiry.objects.filter(message="Test message").exists())
        self.assertEqual(Inquiry.objects.get(message="Test message").listing, self.listing)
        self.assertEqual(Inquiry.objects.get(message="Test message").sender, self.collector)

    def test_seller_cannot_send_inquiry_to_their_own_listing(self):
        self.client.force_login(self.seller)
        response = self.client.post(reverse("inquiries:create", kwargs={"listing_pk": self.listing.pk}), data={"message": "Test message"})

        self.assertEqual(response.status_code, 403)
        self.assertFalse(Inquiry.objects.filter(message="Test message").exists())

    def test_collector_cannot_send_inquiry_to_sold_or_hidden_listing(self):
        self.client.force_login(self.collector)
        for status in [Listing.StatusChoices.HIDDEN, Listing.StatusChoices.SOLD]:
            self.listing.status = status
            self.listing.save()
            response = self.client.post(reverse("inquiries:create", kwargs={"listing_pk": self.listing.pk}), data={"message": "Test message"})

            self.assertEqual(response.status_code, 404)
            self.assertFalse(Inquiry.objects.filter(message="Test message").exists())

    def test_collector_submits_invalid_inquiry(self):
        self.client.force_login(self.collector)
        response = self.client.post(reverse("inquiries:create", kwargs={"listing_pk": self.listing.pk}), data={"message": ""})

        self.assertEqual(response.status_code, 200)
        self.assertFalse(Inquiry.objects.filter(message="").exists())
        self.assertTrue("message" in response.context["form"].errors)

