from django.db.models import ProtectedError
from django.test import TestCase
from django.urls import reverse
from django.utils.text import slugify

from catalog.models import Artist, Genre, Label
from testutils.helpers import make_seller, make_artist, make_genre, make_label, make_listing


class TestCatalog(TestCase):
    def setUp(self):
        self.seller = make_seller()
        self.genre = make_genre()
        self.label = make_label()

    def test_artist_and_genre_slugs_are_generated(self):
        genre = make_genre(name="Newly Created Genre")
        self.assertEqual(genre.slug, slugify(genre.name))

        artist = make_artist(self.seller)
        self.assertEqual(artist.slug, slugify(artist.name))

    def test_delete_artist_raises_protect_error(self):
        artist = make_artist(self.seller)
        artist.listings.add(make_listing(self.seller, artist, self.genre, self.label))

        self.assertRaises(ProtectedError, artist.delete)

    def test_delete_creator_raises_protect_error(self):
        seller = make_seller(username="Deleted Seller", email="deleted@example.com")
        artist = make_artist(seller)

        self.assertRaises(ProtectedError, seller.delete)

    def test_genres_and_labels_are_seeded(self):
        self.assertTrue(Genre.objects.filter(slug="hip-hop").exists())
        self.assertGreater(Genre.objects.count(), 0)
        self.assertGreater(Label.objects.count(), 0)

    def test_non_owner_cannot_edit_artist(self):
        second_seller = make_seller(username="Second Seller", email="second@example.com")
        artist = make_artist(self.seller)
        self.client.force_login(second_seller)
        response = self.client.post(
            reverse("catalog:edit_artist", kwargs={"pk": artist.pk}),
            data={
                "name": "New name",
                "country": "USA",
                "created_by": self.seller
            }
        )

        self.assertEqual(response.status_code, 403)
        self.assertEqual(artist.name, "Nas")

    def test_cannot_delete_artist_with_listings(self):
        artist = make_artist(self.seller)
        listing = make_listing(self.seller, artist, self.genre, self.label)

        self.assertRaises(ProtectedError, artist.delete)
        self.assertTrue(Artist.objects.filter(pk=artist.pk).exists())