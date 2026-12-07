from django.db.models import Model
from django.test import TestCase
from django.urls import reverse

from listings.models import Listing
from testutils.helpers import make_seller, make_user, make_collector, make_listing, make_artist, make_genre, make_image


class ListingsTests(TestCase):
    def setUp(self):
        self.seller = make_seller()
        self.user = make_user()
        self.collector = make_collector()

    def test_anonymous_user_cannot_open_my_listings(self):
        response = self.client.get(reverse("listings:my_listings"))

        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, reverse("accounts:login") + "?next=" + reverse("listings:my_listings"))

    def test_collector_cannot_open_my_listings(self):
        self.client.force_login(self.collector)
        response = self.client.get(reverse("listings:my_listings"))

        self.assertEqual(response.status_code, 403)

    def test_seller_can_open_my_listings(self):
        self.client.force_login(self.seller)
        second_seller = make_seller(username="second_seller", email="second_seller@example.com")

        genre = make_genre()
        artist = make_artist(seller=self.seller)
        first = make_listing(seller=self.seller, artist=artist, genre=genre)
        second = make_listing(seller=second_seller, artist=artist, genre=genre)

        response = self.client.get(reverse("listings:my_listings"))

        self.assertEqual(response.status_code, 200)
        self.assertCountEqual(response.context["listings"], [first])

    def test_seller_can_filter_listings_by_status(self):
        self.client.force_login(self.seller)

        genre = make_genre()
        artist = make_artist(seller=self.seller)

        active = make_listing(status=Listing.StatusChoices.ACTIVE, seller=self.seller, artist=artist,
                              genre=genre, title="Active Listing")

        sold = make_listing(status=Listing.StatusChoices.SOLD, seller=self.seller, artist=artist,
                            genre=genre, title="Sold Listing")

        hidden = make_listing(status=Listing.StatusChoices.HIDDEN, seller=self.seller, artist=artist,
                                genre=genre, title="Hidden Listing")

        expected_listings_by_status = {
            "active": [active],
            "sold": [sold],
            "hidden": [hidden],
            "all": [active, sold, hidden]
        }

        for parameter, expected_listings in expected_listings_by_status.items():
            with self.subTest(parameter=parameter):
                response = self.client.get(reverse("listings:my_listings") + f"?status={parameter}")

                self.assertEqual(response.status_code, 200)
                self.assertCountEqual(response.context["listings"], expected_listings)

    def test_non_owner_cannot_edit_listing(self):
        listing = make_listing(title="Original Title", seller=self.seller, artist=make_artist(seller=self.seller), genre=make_genre())
        second_seller = make_seller(username="second_seller", email="second_seller@example.com")
        self.client.force_login(second_seller)
        response = self.client.post(
            reverse("listings:edit", kwargs={"pk": listing.pk}),
            data={
                "title": "New Title",
                "release_year": 1950,
                "media_condition": "VG+",
                "sleeve_condition": "VG+",
                "price": 10.00,
                "genres": [listing.genres.first().pk],
                "status": listing.status,
                "cover": make_image()
            }
        )

        listing.refresh_from_db()

        self.assertEqual(response.status_code, 403)
        self.assertEqual(listing.title, "Original Title")

    def test_owner_can_edit_listing(self):
        listing = make_listing(title="Original Title", seller=self.seller, artist=make_artist(seller=self.seller),
                               genre=make_genre())
        self.client.force_login(self.seller)
        response = self.client.post(
            reverse("listings:edit", kwargs={"pk": listing.pk}),
            data={
                "title": "New Title",
                "release_year": 1950,
                "media_condition": "VG+",
                "sleeve_condition": "VG+",
                "price": 10.00,
                "genres": [listing.genres.first().pk],
                "status": listing.status,
                "cover": make_image()
            }
        )

        listing.refresh_from_db()

        self.assertRedirects(response, reverse("listings:detail", kwargs={"pk": listing.pk}))
        self.assertEqual(listing.title, "New Title")

    def test_non_owner_cannot_delete_listing(self):
        listing = make_listing(seller=self.seller, artist=make_artist(seller=self.seller), genre=make_genre())
        second_seller = make_seller(username="second_seller", email="second_seller@example.com")
        self.client.force_login(second_seller)
        response = self.client.post(
            reverse("listings:delete", kwargs={"pk": listing.pk})
        )

        listing.refresh_from_db()

        self.assertEqual(response.status_code, 403)
        self.assertTrue(Listing.objects.filter(pk=listing.pk).exists())

    def test_owner_can_delete_listing(self):
        listing = make_listing(seller=self.seller, artist=make_artist(seller=self.seller), genre=make_genre())
        self.client.force_login(self.seller)
        response = self.client.post(
            reverse("listings:delete", kwargs={"pk": listing.pk})
        )

        self.assertRedirects(response, reverse("listings:my_listings"))
        self.assertFalse(Listing.objects.filter(pk=listing.pk).exists())

    def test_owner_can_open_hidden_listing(self):
        listing = make_listing(seller=self.seller, artist=make_artist(seller=self.seller), genre=make_genre(), status=Listing.StatusChoices.HIDDEN)
        self.client.force_login(self.seller)
        response = self.client.get(reverse("listings:detail", kwargs={"pk": listing.pk}))

        self.assertEqual(response.status_code, 200)

    def test_non_owner_cannot_open_hidden_listing(self):
        listing = make_listing(seller=self.seller, artist=make_artist(seller=self.seller), genre=make_genre(), status=Listing.StatusChoices.HIDDEN)
        self.client.force_login(self.user)
        response = self.client.get(reverse("listings:detail", kwargs={"pk": listing.pk}))

        self.assertEqual(response.status_code, 404)

    def test_user_can_toggle_favourite(self):
        self.client.force_login(self.collector)
        listing = make_listing(seller=self.seller, artist=make_artist(seller=self.seller), genre=make_genre())
        self.client.post(reverse("listings:toggle_favourite", kwargs={"pk": listing.pk}))

        listing.refresh_from_db()
        self.assertTrue(listing.favourited_by.filter(pk=self.collector.pk).exists())

        self.client.post(reverse("listings:toggle_favourite", kwargs={"pk": listing.pk}))
        listing.refresh_from_db()
        self.assertFalse(listing.favourited_by.filter(pk=self.collector.pk).exists())

    def test_seller_cannot_favourite_own_listing(self):
        listing = make_listing(seller=self.seller, artist=make_artist(seller=self.seller), genre=make_genre())
        self.client.force_login(self.seller)
        response = self.client.post(reverse("listings:toggle_favourite", kwargs={"pk": listing.pk}))

        listing.refresh_from_db()
        self.assertEqual(response.status_code, 403)
        self.assertFalse(listing.favourited_by.filter(pk=self.seller.pk).exists())
