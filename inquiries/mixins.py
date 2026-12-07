from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin


class InquirySenderRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    def test_func(self):
        inquiry = self.get_object()
        return self.request.user == inquiry.sender and not inquiry.is_read
