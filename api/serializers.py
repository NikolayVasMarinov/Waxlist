from rest_framework import serializers

from catalog.models import Genre, Artist
from listings.models import Listing


class ListingSerializer(serializers.ModelSerializer):
    artist_name = serializers.CharField(source="artist.name", read_only=True)
    label_name = serializers.CharField(source="label.name", read_only=True, allow_null=True)
    class Meta:
        model = Listing
        fields = [
            "id", "title", "price", "artist",
            "genres", "label", "cover", "status",
            "release_year", "catalogue_number",
            "pressing_country", "media_condition",
            "sleeve_condition", "description",
            "seller", "artist_name", "label_name"
        ]
        read_only_fields = ["id", "seller", "artist_name"]

class GenreSerializer(serializers.ModelSerializer):
    class Meta:
        model = Genre
        fields = ["id", "name", "slug"]
        read_only_fields = ["id", "slug"]

class ArtistSerializer(serializers.ModelSerializer):
    class Meta:
        model = Artist
        fields = ["id", "name", "slug", "country", "bio"]
        read_only_fields = ["id", "slug"]