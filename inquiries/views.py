import logging

from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin, PermissionRequiredMixin
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse_lazy
from django.views import View
from django.views.generic import CreateView, ListView, DeleteView, UpdateView
from django.views.generic.detail import SingleObjectMixin
from kombu.exceptions import OperationalError

from inquiries.forms import InquiryForm
from inquiries.mixins import InquirySenderRequiredMixin
from inquiries.models import Inquiry
from inquiries.tasks import send_inquiry_notification
from core.mixins import SellerRequiredMixin
from listings.models import Listing

logger = logging.getLogger(__name__)


# Create your views here.
class InquiryCreateView(LoginRequiredMixin, PermissionRequiredMixin, UserPassesTestMixin, CreateView):
    permission_required = "inquiries.add_inquiry"

    model = Inquiry
    form_class = InquiryForm
    template_name = "listings/detail.html"

    def get_success_url(self):
        return self.object.listing.get_absolute_url()

    def test_func(self):
        self.listing = get_object_or_404(Listing.objects.active(), pk=self.kwargs["listing_pk"])

        return self.listing.seller != self.request.user

    def form_valid(self, form):
        form.instance.listing = self.listing
        form.instance.sender = self.request.user

        response = super().form_valid(form)

        inquiry_pk = self.object.pk

        def callback():
            try:
                send_inquiry_notification.delay(inquiry_pk)
            except OperationalError:
                logger.exception("Failed to send inquiry notification for inquiry %s", inquiry_pk)

        messages.success(self.request, "Your inquiry was sent successfully.")

        transaction.on_commit(callback)

        return response

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        context["listing"] = self.listing
        context["favourite_count"] = self.listing.favourited_by.count()

        context["inquiry_form"] = context["form"]
        context["show_inquiry_form"] = True

        return context

class InboxView(SellerRequiredMixin, PermissionRequiredMixin, ListView):
    permission_required = "inquiries.view_inquiry"

    model = Inquiry
    template_name = "inquiries/inbox.html"
    context_object_name = "inquiries"

    def get_queryset(self):
        return (
            Inquiry.objects
            .received_by(self.request.user)
            .select_related("sender", "listing")
        )

class MarkInquiryReadView(SellerRequiredMixin, PermissionRequiredMixin, SingleObjectMixin, View):
    permission_required = "inquiries.change_inquiry"

    model = Inquiry
    http_method_names = ["post"]

    def get_queryset(self):
        return Inquiry.objects.received_by(self.request.user)

    def post(self, request, *args, **kwargs):
        inquiry = self.get_object()
        inquiry.is_read = True
        inquiry.save(update_fields=["is_read"])

        return redirect("inquiries:inbox")

class InquiryDeleteView(SellerRequiredMixin, PermissionRequiredMixin, DeleteView):
    permission_required = "inquiries.delete_inquiry"

    model = Inquiry
    success_url = reverse_lazy("inquiries:inbox")
    template_name = "inquiries/inquiry_confirm_delete.html"

    def get_queryset(self):
        return Inquiry.objects.received_by(self.request.user)

    def form_valid(self, form):
        response = super().form_valid(form)

        messages.success(
            self.request,
            f"Inquiry by {self.object.sender.username} was deleted successfully."
        )
        return response

class MyInquiriesView(LoginRequiredMixin, PermissionRequiredMixin, ListView):
    permission_required = "inquiries.view_inquiry"

    model = Inquiry
    template_name = "inquiries/my_inquiries.html"
    context_object_name = "inquiries"

    def get_queryset(self):
        return (
            Inquiry.objects
            .sent_by(self.request.user)
            .select_related("listing")
        )

class InquiryEditView(InquirySenderRequiredMixin, PermissionRequiredMixin, UpdateView):
    permission_required = "inquiries.change_inquiry"

    model = Inquiry
    form_class = InquiryForm
    template_name = "inquiries/my_inquiries.html"
    success_url = reverse_lazy("inquiries:my_inquiries")
    http_method_names = ["post", "options"]

    def get_queryset(self):
        return (
            Inquiry.objects
            .sent_by(self.request.user)
            .select_related("listing")
        )

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(
            self.request,
            f"Your inquiry was updated successfully."
        )
        return response

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        context["inquiries"] = self.get_queryset()
        context["editing_inquiry_id"] = self.kwargs["pk"]
        return context

class InquiryWithdrawView(InquirySenderRequiredMixin, PermissionRequiredMixin, DeleteView):
    permission_required = "inquiries.delete_inquiry"

    model = Inquiry
    template_name = "inquiries/inquiry_confirm_withdraw.html"
    success_url = reverse_lazy("inquiries:my_inquiries")

    def get_queryset(self):
        return Inquiry.objects.sent_by(self.request.user)

    def form_valid(self, form):
        response = super().form_valid(form)

        messages.success(
            self.request,
            f"Your inquiry has been withdrawn."
        )
        return response