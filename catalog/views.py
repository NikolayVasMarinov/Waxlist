from django.contrib.auth.mixins import PermissionRequiredMixin
from django.db.models import ProtectedError, Count, Q
from django.shortcuts import redirect
from django.urls import reverse_lazy, reverse
from django.views.generic import CreateView, UpdateView, DeleteView, ListView, DetailView
from django.contrib import messages

from catalog.forms import ArtistForm
from catalog.mixins import ArtistOwnerRequiredMixin
from catalog.models import Artist
from core.mixins import SellerRequiredMixin
from listings.models import Listing


# Create your views here.
class ArtistCreateView(SellerRequiredMixin, PermissionRequiredMixin, CreateView):
    permission_required = "catalog.add_artist"

    model = Artist
    form_class = ArtistForm
    success_url = reverse_lazy("catalog:artist_list")
    template_name = "catalog/artist_form.html"

    def form_valid(self, form):
        form.instance.created_by = self.request.user

        response = super().form_valid(form)
        messages.success(self.request, "Artist created successfully.")
        return response

class ArtistEditView(ArtistOwnerRequiredMixin, PermissionRequiredMixin, UpdateView):
    permission_required = "catalog.change_artist"

    model = Artist
    form_class = ArtistForm
    template_name = "catalog/artist_form.html"
    context_object_name = "artist"

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, "Artist updated successfully.")
        return response

class ArtistDeleteView(ArtistOwnerRequiredMixin, PermissionRequiredMixin, DeleteView):
    permission_required = "catalog.delete_artist"

    model = Artist
    success_url = reverse_lazy("catalog:artist_list")
    template_name = "catalog/artist_confirm_delete.html"
    context_object_name = "artist"

    def form_valid(self, form):
        try:
            response = super().form_valid(form)
            messages.success(self.request, "Artist deleted successfully.")
        except ProtectedError:
            messages.error(self.request, "This artist cannot be deleted because there are record listings associated with them.")
            return redirect(self.object.get_absolute_url())
        return response

class ArtistListView(ListView):
    model = Artist
    template_name = "catalog/artist_list.html"
    context_object_name = "artists"
    paginate_by = 32

    def get_queryset(self):
        return (
            Artist.objects
            .annotate(listings_count=Count("listings", filter=Q(listings__status=Listing.StatusChoices.ACTIVE)))
            .order_by("-listings_count", "name")
            .select_related("created_by")
        )

class ArtistDetailView(DetailView):
    model = Artist
    template_name = "catalog/artist_detail.html"
    context_object_name = "artist"

    def get_queryset(self):
        return Artist.objects.select_related("created_by")

    def get_context_data(self, **kwargs):
        kwargs["listings"] = (
            Listing.objects
            .filter(artist=self.object)
            .visible_to(self.request.user)
            .select_related("artist", "seller", "label")
            .prefetch_related("genres")
        )
        return super().get_context_data(**kwargs)
