from django.urls import path, include

from catalog.views import ArtistCreateView, ArtistDetailView, ArtistListView, ArtistEditView, ArtistDeleteView

app_name = "catalog"

urlpatterns = [
    path("artists/", include([
        path("", ArtistListView.as_view(), name="artist_list"),
        path("create/", ArtistCreateView.as_view(), name="create_artist"),
        path("<int:pk>/", include([
            path("", ArtistDetailView.as_view(), name="artist_detail"),
            path("edit/", ArtistEditView.as_view(), name="edit_artist"),
            path("delete/", ArtistDeleteView.as_view(), name="delete_artist"),
        ])),
    ])),
]