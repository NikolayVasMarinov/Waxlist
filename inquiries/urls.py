from django.urls import path, include

from inquiries.views import InboxView, InquiryCreateView, MarkInquiryReadView, InquiryDeleteView, MyInquiriesView, \
    InquiryWithdrawView, InquiryEditView

app_name = "inquiries"

urlpatterns = [
    path("", InboxView.as_view(), name="inbox"),
    path("listing/<int:listing_pk>/new/", InquiryCreateView.as_view(), name="create"),
    path("<int:pk>/", include([
        path("edit/", InquiryEditView.as_view(), name="edit"),
        path("withdraw/", InquiryWithdrawView.as_view(), name="withdraw"),
        path("delete/", InquiryDeleteView.as_view(), name="delete"),
        path("mark_read/", MarkInquiryReadView.as_view(), name="mark_read"),
    ])),
    path("my/", MyInquiriesView.as_view(), name="my_inquiries"),
]