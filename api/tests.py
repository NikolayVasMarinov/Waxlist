from django.contrib.auth.models import Group
from rest_framework import status
from rest_framework.test import APITestCase

from listings.models import Listing
from testutils.helpers import make_seller, make_genre, make_artist, make_listing, make_image


# Create your tests here.
class APIViewsTests(APITestCase):
    def setUp(self):
        self.password = "StrongPassword123!"
        self.user = make_seller(password=self.password)
        self.client.force_authenticate(user=self.user)
        self.collector = make_seller(email="collector@example.com", username="collector")

        seller_group = Group.objects.get(name="Seller")
        seller_group.user_set.add(self.user)

    def test_anonymous_user_can_see_active_and_sold_listings(self):
        self.client.force_authenticate(user=None)
        genre = make_genre()
        artist = make_artist(seller=self.user)

        make_listing(title="1",artist=artist, genre=genre, seller=self.user, status="A")
        make_listing(title="2",artist=artist, genre=genre, seller=self.user, status="S")
        make_listing(title="3",artist=artist, genre=genre, seller=self.user, status="H")

        response = self.client.get("/api/listings/")

        statuses = [item["status"] for item in response.data["results"]]

        self.assertIn("A", statuses)
        self.assertIn("S", statuses)
        self.assertNotIn("H", statuses)

    def test_pagination_on_listings(self):
        genre = make_genre()
        artist = make_artist(seller=self.user)

        for t in range(1, 12):
            listing = make_listing(title=str(t),artist=artist, genre=genre, seller=self.user)

        response = self.client.get("/api/listings/")

        self.assertEqual(response.data["count"], 11)
        self.assertEqual(len(response.data["results"]), 10)
        self.assertIsNotNone(response.data["next"])
        self.assertIsNone(response.data["previous"])

        response = self.client.get("/api/listings/?page=2")

        self.assertEqual(response.data["count"], 11)
        self.assertEqual(len(response.data["results"]), 1)
        self.assertIsNone(response.data["next"])
        self.assertIsNotNone(response.data["previous"])

    def test_seller_can_see_own_hidden_listings(self):
        genre = make_genre()
        artist = make_artist(seller=self.user)
        listing = make_listing(title="1",artist=artist, genre=genre, seller=self.user, status="H")
        response = self.client.get("/api/listings/")

        self.assertEqual(response.data["count"], 1)
        self.assertIn("H", [item["status"] for item in response.data["results"]])

    def test_seller_cannot_see_other_hidden_listings(self):
        genre = make_genre()
        artist = make_artist(seller=self.user)
        other_user = make_seller(email="other@example.com", username="other")
        seller_group = Group.objects.get(name="Seller")
        seller_group.user_set.add(other_user)
        listing = make_listing(title="1",artist=artist, genre=genre, seller=other_user, status="H")

        response = self.client.get("/api/listings/")

        self.assertEqual(response.data["count"], 0)
        self.assertEqual(len(response.data["results"]), 0)

        response = self.client.get(f"/api/listings/{listing.id}/")

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_anonymous_cant_create_listings(self):
        self.client.force_authenticate(user=None)

        initial_count = Listing.objects.count()
        response = self.client.post("/api/listings/")

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        self.assertEqual(Listing.objects.count(), initial_count)

    def test_collectors_cant_create_update_or_delete_listings(self):
        self.client.force_authenticate(user=self.collector)

        initial_count = Listing.objects.count()
        response = self.client.post("/api/listings/")

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        self.assertEqual(Listing.objects.count(), initial_count)

        artist = make_artist(self.user)
        genre = make_genre()
        listing = make_listing(title="1", artist=artist, genre=genre, seller=self.user)
        response = self.client.patch(
            f"/api/listings/{listing.id}/",
            {"title": "Changed title"},
            format="json"
        )
        listing.refresh_from_db()

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        self.assertEqual(listing.title, "1")

        response = self.client.delete(f"/api/listings/{listing.id}/")

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        self.assertTrue(Listing.objects.filter(pk=listing.pk).exists())

    def test_sellers_can_create_listings(self):
        initial_count = Listing.objects.count()

        artist = make_artist(self.user)
        genre = make_genre()

        data = {
            "title": "Test listing",
            "artist": artist.id,
            "genres": [genre.id],
            "price": "25.00",
            "release_year": 1990,
            "media_condition": "NM",
            "sleeve_condition": "NM",
            "cover": make_image(),
        }

        response = self.client.post("/api/listings/", data, format="multipart")

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Listing.objects.count(), initial_count + 1)
        self.assertEqual(response.data["seller"], self.user.id)

    def test_seller_cannot_modify_other_sellers_listings(self):
        other_seller = make_seller(email="other@example.com", username="otherseller")
        seller_group = Group.objects.get(name="Seller")
        other_seller.groups.add(seller_group)

        artist = make_artist(self.user)
        genre = make_genre()
        listing = make_listing(title="1", artist=artist, genre=genre, seller=other_seller)

        response = self.client.patch(f"/api/listings/{listing.id}/", {"title": "2"}, format="json")
        listing.refresh_from_db()

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        self.assertEqual(listing.title, "1")

        response = self.client.put(f"/api/listings/{listing.id}/", {"title": "2"}, format="json")
        listing.refresh_from_db()

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        self.assertEqual(listing.title, "1")

        response = self.client.delete(f"/api/listings/{listing.id}/")

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        self.assertTrue(Listing.objects.filter(pk=listing.pk).exists())

    def test_new_listings_are_active(self):
        artist = make_artist(self.user)
        genre = make_genre()
        for status in [Listing.StatusChoices.SOLD, Listing.StatusChoices.HIDDEN]:
            with self.subTest(status=status):
                data = {
                    "title": "Test listing",
                    "artist": artist.id,
                    "genres": [genre.id],
                    "price": "25.00",
                    "release_year": 1990,
                    "media_condition": "NM",
                    "sleeve_condition": "NM",
                    "cover": make_image(),
                    "status": status
                }

                response = self.client.post(
                    "/api/listings/",
                    data,
                    format="multipart"
                )

                created_listing = Listing.objects.get(pk=response.data["id"])

                self.assertEqual(created_listing.status,Listing.StatusChoices.ACTIVE)

    def test_owners_can_update_their_listings(self):
        artist = make_artist(self.user)
        genre = make_genre()
        listing = make_listing(seller=self.user, artist=artist, genre=genre)

        data = {
            "title": "test",
            "artist": artist.id,
            "genres": [genre.id],
            "price": "25.00",
            "release_year": 1990,
            "media_condition": "NM",
            "sleeve_condition": "NM",
            "cover": make_image(),
            "status": Listing.StatusChoices.HIDDEN
        }

        response = self.client.put(
            f"/api/listings/{listing.id}/",
            data,
            format="multipart"
        )
        listing.refresh_from_db()

        self.assertEqual(listing.status, Listing.StatusChoices.HIDDEN)
        self.assertEqual(listing.title, "test")

        response = self.client.delete(f"/api/listings/{listing.id}/")
        self.assertFalse(Listing.objects.filter(pk=listing.pk).exists())
