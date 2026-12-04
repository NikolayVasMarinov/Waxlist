from django.urls import path

from listings.views import ListingsListView, ListingDetailView

app_name = "listings"
urlpatterns = [
    path('', ListingsListView.as_view(), name="list"),
    path('<int:pk>/', ListingDetailView.as_view(), name="detail")
]