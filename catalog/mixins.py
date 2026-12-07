from django.contrib.auth.mixins import UserPassesTestMixin, LoginRequiredMixin


class ArtistOwnerRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    def test_func(self):
        return self.get_object().created_by == self.request.user