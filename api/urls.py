from rest_framework import routers

from api.views import ArtistViewSet, GenreViewSet, ListingViewSet

router = routers.DefaultRouter()

router.register("listings", ListingViewSet, basename="listing")
router.register(r"artists", ArtistViewSet, basename="artist")
router.register(r"genres", GenreViewSet, basename="genre")

urlpatterns = router.urls