from django.urls import path

from inquiries.views import InboxView, InquiryCreateView, MarkInquiryReadView, InquiryDeleteView, MyInquiresView

app_name = "inquiries"

urlpatterns = [
    path("", InboxView.as_view(), name="inbox"),
    path("listing/<int:listing_pk>/new/", InquiryCreateView.as_view(), name="create"),
    path("<int:pk>/read/", MarkInquiryReadView.as_view(), name="mark_read"),
    path("<int:pk>/delete/", InquiryDeleteView.as_view(), name="delete"),
    path("my/", MyInquiresView.as_view(), name="my_inquiries"),
]