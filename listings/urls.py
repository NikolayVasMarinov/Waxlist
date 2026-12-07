from django.urls import path, include

from listings.views import ListingsListView, ListingDetailView, ListingCreateView, MarkAsSoldView, ListingEditView, \
    ListingDeleteView, MyListingsView, MyFavouriteListingsView, ListingFavouriteToggleView

app_name = "listings"
urlpatterns = [
    path("", ListingsListView.as_view(), name="list"),
    path("my-listings/", MyListingsView.as_view(), name="my_listings"),
    path("create/", ListingCreateView.as_view(), name="create"),
    path("favourites/", MyFavouriteListingsView.as_view(), name="favourites"),
    path('<int:pk>/', include([
        path("", ListingDetailView.as_view(), name="detail"),
        path("mark-sold/", MarkAsSoldView.as_view(), name="mark_sold"),
        path("edit/", ListingEditView.as_view(), name="edit"),
        path("delete/", ListingDeleteView.as_view(), name="delete"),
        path("favourite/", ListingFavouriteToggleView.as_view(), name="toggle_favourite")
    ]))
]