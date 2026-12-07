from django.contrib import messages
from django.contrib.auth.mixins import PermissionRequiredMixin
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.views.generic import ListView, CreateView, UpdateView, DeleteView, View
from django.views.generic.detail import DetailView, SingleObjectMixin

from core.mixins import SellerRequiredMixin
from inquiries.forms import InquiryForm
from listings.forms import ListingCreateForm, ListingUpdateForm
from listings.mixins import ListingOwnerRequiredMixin
from listings.models import Listing


# Create your views here.
class ListingsListView(ListView):
    model = Listing
    paginate_by = 16
    context_object_name = "listings"
    template_name = "listings/list.html"

    def get_queryset(self):
        return (
            Listing.objects
            .active()
            .select_related("artist", "seller", "label")
            .prefetch_related("genres")
        )


class ListingDetailView(DetailView):
    model = Listing
    context_object_name = "listing"
    template_name = "listings/detail.html"

    def get_queryset(self):
        return (
            Listing.objects
            .visible_to(self.request.user)
            .select_related("artist", "seller", "label")
            .prefetch_related("genres")
        )


    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        context["favourite_count"] = self.object.favourited_by.count()
        context["inquiry_form"] = InquiryForm()

        return context

class ListingCreateView(SellerRequiredMixin, PermissionRequiredMixin, CreateView):
    permission_required = "listings.add_listing"

    model = Listing
    form_class = ListingCreateForm
    template_name = "listings/form.html"

    def form_valid(self, form):
        form.instance.seller = self.request.user
        response = super().form_valid(form)

        messages.success(
            self.request,
            "Your listing has been published!"
        )
        return response

class ListingEditView(ListingOwnerRequiredMixin, PermissionRequiredMixin, UpdateView):
    permission_required = "listings.change_listing"

    model = Listing
    form_class = ListingUpdateForm
    context_object_name = "listing"
    template_name = "listings/form.html"

    def form_valid(self, form):
        response = super().form_valid(form)

        messages.success(
            self.request,
            "Your listing has been updated."
        )
        return response

class ListingDeleteView(ListingOwnerRequiredMixin, PermissionRequiredMixin, DeleteView):
    permission_required = "listings.delete_listing"

    model = Listing
    context_object_name = "listing"
    template_name = "listings/confirm_delete.html"
    success_url = reverse_lazy("listings:my_listings")

    def form_valid(self, form):
        response = super().form_valid(form)

        messages.success(
            self.request,
            "Your listing and its associated inquiries have been deleted."
        )
        return response

class MarkAsSoldView(ListingOwnerRequiredMixin, PermissionRequiredMixin, SingleObjectMixin, View):
    permission_required = "listings.change_listing"

    model = Listing
    http_method_names = ["post"]

    def post(self, request, *args, **kwargs):
        listing = self.get_object()

        if listing.status == Listing.StatusChoices.ACTIVE:
            listing.status = Listing.StatusChoices.SOLD

            listing.save(update_fields=["status", "updated_at"])

            messages.success(
                request,
                "Your listing has been marked as sold. "
                "Its inquiries have been preserved."
            )

        else:
            messages.info(
                request,
                "Only active listings can be marked as sold."
            )

        return redirect(listing.get_absolute_url())

class MyListingsView(SellerRequiredMixin, PermissionRequiredMixin, ListView):
    permission_required = "listings.view_listing"

    model = Listing
    context_object_name = "listings"
    template_name = "listings/my_listings.html"

    def get_queryset(self):
        listings = (
            Listing.objects
            .filter(seller=self.request.user)
            .select_related("artist", "seller", "label")
            .prefetch_related("genres")
        )

        status = self.request.GET.get("status", "all")

        if status == "active":
            listings = listings.filter(status=Listing.StatusChoices.ACTIVE)
        elif status == "sold":
            listings = listings.filter(status=Listing.StatusChoices.SOLD)
        elif status == "hidden":
            listings = listings.filter(status=Listing.StatusChoices.HIDDEN)

        return listings