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

    def test_seller_can_only_see_inquiries_for_own_listings(self):
        self.client.force_login(self.seller)
        first = make_inquiry(listing=self.listing, sender=self.collector)

        second_seller = make_seller(username="second_seller", email="second_seller@example.com")
        second_listing = make_listing(seller=second_seller, genre=self.listing.genres.first(), artist=self.listing.artist)
        second = make_inquiry(listing=second_listing, sender=self.collector)

        response = self.client.get(reverse("inquiries:inbox"))

        self.assertEqual(response.status_code, 200)
        self.assertCountEqual(response.context["inquiries"], [first])

    def test_collector_can_only_see_their_own_inquiries(self):
        self.client.force_login(self.collector)
        first = make_inquiry(listing=self.listing, sender=self.collector)

        second_collector = make_collector(username="second_collector", email="second_collector@example.com")
        second = make_inquiry(listing=self.listing, sender=second_collector)

        response = self.client.get(reverse("inquiries:my_inquiries"))

        self.assertEqual(response.status_code, 200)
        self.assertCountEqual(response.context["inquiries"], [first])

    def test_seller_can_mark_own_inquiry_as_read(self):
        self.client.force_login(self.seller)
        inquiry = make_inquiry(listing=self.listing, sender=self.collector)

        self.assertFalse(inquiry.is_read)

        response = self.client.post(reverse("inquiries:mark_read", kwargs={"pk": inquiry.pk}))

        inquiry.refresh_from_db()

        self.assertRedirects(response, reverse("inquiries:inbox"))
        self.assertTrue(inquiry.is_read)

    def test_seller_cannot_mark_other_inquiry_as_read(self):
        second_seller = make_seller(username="second_seller", email="second_seller@example.com")
        self.client.force_login(second_seller)
        inquiry = make_inquiry(listing=self.listing, sender=self.collector)

        self.assertFalse(inquiry.is_read)

        response = self.client.post(reverse("inquiries:mark_read", kwargs={"pk": inquiry.pk}))

        inquiry.refresh_from_db()

        self.assertEqual(response.status_code, 404)
        self.assertFalse(inquiry.is_read)

    def test_seller_deletes_received_inquiry(self):
        self.client.force_login(self.seller)
        inquiry = make_inquiry(listing=self.listing, sender=self.collector)

        response = self.client.post(reverse("inquiries:delete", kwargs={"pk": inquiry.pk}))

        self.assertRedirects(response, reverse("inquiries:inbox"))
        self.assertFalse(Inquiry.objects.filter(pk=inquiry.pk).exists())

    def test_seller_cannot_delete_other_inquiry(self):
        second_seller = make_seller(username="second_seller", email="second_seller@example.com")
        self.client.force_login(second_seller)
        inquiry = make_inquiry(listing=self.listing, sender=self.collector)

        response = self.client.post(reverse("inquiries:delete", kwargs={"pk": inquiry.pk}))

        self.assertEqual(response.status_code, 404)
        self.assertTrue(Inquiry.objects.filter(pk=inquiry.pk).exists())

    def test_get_request_for_mark_as_read_gets_405(self):
        self.client.force_login(self.seller)
        inquiry = make_inquiry(listing=self.listing, sender=self.collector)

        response = self.client.get(reverse("inquiries:mark_read", kwargs={"pk": inquiry.pk}))

        self.assertEqual(response.status_code, 405)

    def test_sender_can_edit_unread_query(self):
        inquiry = make_inquiry(listing=self.listing, sender=self.collector)
        self.client.force_login(inquiry.sender)
        response = self.client.post(
            reverse("inquiries:edit", kwargs={"pk": inquiry.pk}),
            data={
                "message": "New message",
                "sender": inquiry.sender,
                "listing": inquiry.listing
            }
        )

        inquiry.refresh_from_db()

        self.assertRedirects(response, reverse("inquiries:my_inquiries"))
        self.assertEqual(inquiry.message, "New message")

    def test_sender_cannot_edit_read_inquiry(self):
        inquiry = make_inquiry(listing=self.listing, sender=self.collector)
        inquiry.is_read = True
        inquiry.save()
        self.client.force_login(inquiry.sender)
        response = self.client.post(
            reverse("inquiries:edit", kwargs={"pk": inquiry.pk}),
            data={
                "message": "New message",
                "sender": inquiry.sender,
                "listing": inquiry.listing
            }
        )

        inquiry.refresh_from_db()

        self.assertEqual(response.status_code, 403)
        self.assertEqual(inquiry.message, "Test message")
