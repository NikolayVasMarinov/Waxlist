from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin


class InquirySenderRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    def test_func(self):
        return self.request.user == self.get_object().created_by and not self.get_object().is_read
