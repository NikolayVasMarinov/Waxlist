from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import ListView
from django.views.generic.detail import DetailView

from listings.models import Listing


# Create your views here.
class ListingsListView(ListView):
    model = Listing
    paginate_by = 16
    template_name = "/"

    def get_queryset(self):
        return (
            Listing.objects
            .filter(status=Listing.StatusChoices.ACTIVE)
            .select_related("artist", "seller", "label")
            .prefetch_related("genre")
        )


class ListingDetailView(DetailView):
    model = Listing
    template_name = "/"

    def get_queryset(self, queryset=None):
        return (
            Listing.objects
            .select_related("artist", "seller", "label")
            .prefetch_related("genre", "favourited_by")
        )


    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        context["favourite_count"] = self.object.favourited_by.count()

        return context
