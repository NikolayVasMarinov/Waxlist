from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin


class ListingOwnerRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    def test_func(self):
        return self.get_object().seller == self.request.user