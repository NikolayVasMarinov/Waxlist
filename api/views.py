from rest_framework import viewsets

from api.permissions import IsSellerOrReadOnly, IsOwnerOrReadOnly
from api.serializers import ListingSerializer, ArtistSerializer, GenreSerializer
from catalog.models import Artist, Genre
from listings.models import Listing


# Create your views here.
class ListingViewSet(viewsets.ModelViewSet):
    serializer_class = ListingSerializer
    permission_classes = [IsSellerOrReadOnly, IsOwnerOrReadOnly]

    def get_queryset(self):
        return (
            Listing.objects
            .visible_to(self.request.user)
            .select_related("seller", "artist", "label")
            .prefetch_related("genres")
        )

    def perform_create(self, serializer):
        serializer.save(seller=self.request.user, status=Listing.StatusChoices.ACTIVE)

class ArtistViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Artist.objects.all()
    serializer_class = ArtistSerializer

class GenreViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Genre.objects.all()
    serializer_class = GenreSerializer