from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin, PermissionRequiredMixin
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse_lazy
from django.views import View
from django.views.generic import CreateView, ListView, DeleteView
from django.views.generic.detail import SingleObjectMixin

from inquiries.forms import InquiryForm
from inquiries.models import Inquiry
from listings.mixins import SellerRequiredMixin
from listings.models import Listing


# Create your views here.
class InquiryCreateView(LoginRequiredMixin, PermissionRequiredMixin, UserPassesTestMixin, CreateView):
    permission_required = "inquiries.add_inquiry"
    raise_exception = True

    model = Inquiry
    form_class = InquiryForm

    def get_success_url(self):
        return reverse_lazy(
            "listings:detail",
            kwargs={"pk": self.object.listing.pk}
        )

    def test_func(self):
        self.listing = get_object_or_404(Listing.objects.active(), pk=self.kwargs["listing_pk"])

        return self.listing.seller != self.request.user

    def form_valid(self, form):
        form.instance.listing = self.listing
        form.instance.sender = self.request.user

        messages.success(self.request, "Your inquiry was sent successfully.")

        return super().form_valid(form)

class InboxView(SellerRequiredMixin, PermissionRequiredMixin, ListView):
    permission_required = "inquiries.view_inquiry"
    raise_exception = True

    model = Inquiry
    template_name = "inquiries/inbox.html"
    context_object_name = "inquiries"

    def get_queryset(self):
        return (
            Inquiry.objects
            .filter(listing__seller=self.request.user)
            .select_related("sender", "listing")
        )

class MarkInquiryReadView(SellerRequiredMixin, PermissionRequiredMixin, SingleObjectMixin, View):
    permission_required = "inquiries.change_inquiry"
    raise_exception = True

    model = Inquiry
    http_method_names = ["post"]

    def get_queryset(self):
        return Inquiry.objects.filter(listing__seller=self.request.user)

    def post(self, request, *args, **kwargs):
        inquiry = self.get_object()
        inquiry.read = True
        inquiry.save()

        return redirect("inquiries:inbox")

class InquiryDeleteView(SellerRequiredMixin, PermissionRequiredMixin, DeleteView):
    permission_required = "inquiries.delete_inquiry"
    raise_exception = True

    model = Inquiry
    success_url = reverse_lazy("inquiries:inbox")

    def get_queryset(self):
        return Inquiry.objects.filter(listing__seller=self.request.user)

    def form_valid(self, form):
        messages.success(
            self.request,
            f"Inquiry by {self.object.sender.username} was deleted successfully."
        )
        return super().form_valid(form)

class MyInquiresView(LoginRequiredMixin, PermissionRequiredMixin, ListView):
    permission_required = "inquiries.view_inquiry"
    raise_exception = True

    model = Inquiry
    template_name = "inquiries/my_inquiries.html"
    context_object_name = "inquiries"

    def get_queryset(self):
        return (
            Inquiry.objects
            .filter(sender=self.request.user)
            .select_related("listing")
        )
