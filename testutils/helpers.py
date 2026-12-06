import io

from PIL import Image
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.core.files.uploadedfile import SimpleUploadedFile

from catalog.models import Artist, Genre, Label
from inquiries.models import Inquiry
from listings.models import Listing

User = get_user_model()

def make_user(**kwargs):
    defaults = {
        "username": "testuser",
        "password": "secure12345",
        "email": "testuser@example.com",
    }
    defaults.update(kwargs)

    return User.objects.create_user(**defaults)

def make_collector(**kwargs):
    defaults = {
        "username": "vinylcollector",
        "password": "secure12345",
        "email": "testcollector@example.com",
    }
    defaults.update(kwargs)

    user = make_user(**defaults)

    collector_group = Group.objects.get(name="Collector")
    user.groups.add(collector_group)

    return user

def make_seller(**kwargs) -> User:
    defaults = {
        "username": "vinylseller",
        "password": "secure12345",
        "email": "testseller@example.com",
    }
    defaults.update(kwargs)

    user = make_collector(**defaults)

    seller_group = Group.objects.get(name="Seller")
    user.groups.add(seller_group)

    return user

def make_artist(seller: User, **kwargs) -> Artist:
    defaults = {
        "name": "Nas",
        "country": "USA",
        "created_by": seller,
    }
    defaults.update(kwargs)

    return Artist.objects.create(**defaults)

def make_genre(**kwargs) -> Genre:
    defaults = {
        "name": "Test Genre",
    }
    defaults.update(kwargs)

    return Genre.objects.create(**defaults)

def make_label(**kwargs) -> Label:
    defaults = {
        "name": "Test Records",
        "country": "Test Country",
    }
    defaults.update(kwargs)

    return Label.objects.create(**defaults)

def make_listing(seller: User, artist: Artist, genre: Genre, label: Label | None = None, **kwargs) -> Listing:
    defaults = {
        "title": "Illmatic",
        "release_year": 1994,
        "media_condition": "VG+",
        "sleeve_condition": "VG+",
        "price": "25.00",
        "cover": "covers/illmatic.jpg",
        "seller": seller,
        "artist": artist,
        "label": label,
    }
    defaults.update(kwargs)
    listing = Listing.objects.create(**defaults)
    listing.genres.add(genre)

    return listing

def make_inquiry(sender: User, listing: Listing, **kwargs) -> Inquiry:
    defaults = {
        "sender": sender,
        "listing": listing,
        "message": "Test message",
    }
    defaults.update(kwargs)

    return Inquiry.objects.create(**defaults)

def make_image(name="cover.png", size=(10, 10), color="red"):
    buffer = io.BytesIO()
    Image.new("RGB", size, color).save(buffer, format="PNG")
    return SimpleUploadedFile(name, buffer.getvalue(), content_type="image/png")