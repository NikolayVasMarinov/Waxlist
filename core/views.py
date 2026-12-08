from django.views.generic.base import TemplateView

from listings.models import Listing


# Create your views here.
class HomeView(TemplateView):
    template_name = "core/home.html"

    def get_queryset(self):
        return (
            Listing.objects
            .active()
            .with_favourite_count()
            .with_favourite_status(self.request.user)
            .select_related("artist", "seller", "label")
            .prefetch_related("genres")
            .order_by("-created_at", "pk")
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        listings = self.get_queryset()

        context["latest_listings"] = listings[:8]
        context["popular_listings"] = listings.order_by("-favourite_count", "-created_at", "pk")[:6]
        context["featured_listing"] = (listings.filter(cover__isnull=False)
                                        .exclude(cover="")
                                        .order_by("-favourite_count", "-created_at", "pk")
                                        .first())
        return context