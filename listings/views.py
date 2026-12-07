from django.contrib import messages
from django.contrib.auth.mixins import PermissionRequiredMixin, LoginRequiredMixin
from django.core.exceptions import PermissionDenied
from django.db.models import Q, Count
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.generic import ListView, CreateView, UpdateView, DeleteView, View
from django.views.generic.detail import DetailView, SingleObjectMixin

from core.mixins import SellerRequiredMixin
from inquiries.forms import InquiryForm
from listings.forms import ListingCreateForm, ListingUpdateForm, ListingFilterForm
from listings.mixins import ListingOwnerRequiredMixin
from listings.models import Listing


# Create your views here.
class ListingsListView(ListView):
    model = Listing
    paginate_by = 16
    context_object_name = "listings"
    template_name = "listings/list.html"

    def get_queryset(self):
        self.filter_form = ListingFilterForm(self.request.GET)

        listings = (
            Listing.objects
            .active()
            .with_favourite_count()
            .with_condition_ranks()
            .with_favourite_status(self.request.user)
            .select_related("artist", "seller", "label")
            .prefetch_related("genres")
            .order_by("-created_at", "pk")
        )

        if self.filter_form.is_valid():
            data = self.filter_form.cleaned_data

            title = data.get("title")
            artist = data.get("artist")
            label = data.get("label")
            genres = data.get("genres")
            release_year_from = data.get("release_year_from")
            release_year_to = data.get("release_year_to")
            min_price = data.get("min_price")
            max_price = data.get("max_price")
            condition = data.get("condition")
            sort = data.get("sort")

            if title:
                listings = listings.filter(title__icontains=title)

            if artist:
                listings = listings.filter(artist__name__icontains=artist)

            if label:
                listings = listings.filter(label__name__icontains=label)

            if genres:
                listings = listings.filter(genres__in=genres)

            if release_year_from:
                listings = listings.filter(release_year__gte=release_year_from)

            if release_year_to:
                listings = listings.filter(release_year__lte=release_year_to)

            if min_price is not None:
                listings = listings.filter(price__gte=min_price)

            if max_price is not None:
                listings = listings.filter(price__lte=max_price)

            if condition:
                listings = listings.filter(Q(media_condition=condition) | Q(sleeve_condition=condition))

            sort_ordering = {
                "newest": ("-created_at", "title", "pk"),
                "oldest": ("created_at", "title", "pk"),
                "title": ("title", "-created_at", "pk"),
                "favourite_count": ("-favourite_count", "-created_at", "pk"),
                "cheapest": ("price", "-created_at", "pk"),
                "priciest": ("-price", "-created_at", "pk"),
                "best_condition": ("media_rank", "sleeve_rank", "-created_at", "pk"),
            }

            if sort in sort_ordering:
                listings = listings.order_by(*sort_ordering[sort])

        return listings

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        context["filter_form"] = self.filter_form

        return context


class ListingDetailView(DetailView):
    model = Listing
    context_object_name = "listing"
    template_name = "listings/detail.html"

    def get_queryset(self):
        return (
            Listing.objects
            .visible_to(self.request.user)
            .with_favourite_count()
            .with_condition_ranks()
            .with_favourite_status(self.request.user)
            .select_related("artist", "seller", "label")
            .prefetch_related("genres")
        )


    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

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

class ListingFavouriteToggleView(LoginRequiredMixin, SingleObjectMixin, View):
    model = Listing
    http_method_names = ["post"]

    def get_queryset(self):
        return Listing.objects.active()

    def post(self, request, *args, **kwargs):
        listing = self.get_object()
        if listing.seller == request.user:
            raise PermissionDenied()

        if listing.favourited_by.filter(pk=request.user.pk).exists():
            listing.favourited_by.remove(request.user)
            messages.success(request, "Listing removed from your favourites.")
        else:
            listing.favourited_by.add(request.user)
            messages.success(request, "Listing added to your favourites.")

        next_url = request.POST.get("next", listing.get_absolute_url())

        if url_has_allowed_host_and_scheme(next_url, request.get_host(), request.is_secure()):
            return redirect(next_url)

        return redirect(listing.get_absolute_url())

class MyFavouriteListingsView(LoginRequiredMixin, ListView):
    model = Listing
    paginate_by = 16
    template_name = "listings/favourites.html"
    context_object_name = "listings"

    def get_queryset(self):
        return (
            Listing.objects
            .with_favourite_count()
            .filter(favourited_by=self.request.user)
            .active()
            .with_favourite_status(self.request.user)
            .with_condition_ranks()
            .select_related("artist", "seller", "label")
            .prefetch_related("genres")
            .order_by("-created_at", "pk")
        )
