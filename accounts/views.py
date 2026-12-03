from django.contrib import messages
from django.contrib.auth import get_user_model, login
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.models import Group
from django.contrib.auth.views import LoginView, LogoutView
from django.shortcuts import redirect
from django.urls import reverse
from django.views import View
from django.views.generic import CreateView, UpdateView, DetailView

from accounts.forms import AppUserCreationForm, AppUserChangeForm
from listings.models import Listing

UserModel = get_user_model()


class UserRegisterView(CreateView):
    model = UserModel
    form_class = AppUserCreationForm
    template_name = "accounts/register.html"
    success_url = "/"

    def form_valid(self, form):
        response = super().form_valid(form)

        user = self.object

        collector_group, _ = Group.objects.get_or_create(name="Collector")
        user.groups.add(collector_group)

        login(self.request, user)
        return response


class UserLoginView(LoginView):
    template_name = "accounts/login.html"

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, "Welcome back!")
        return response


class UserLogoutView(LogoutView):
    def post(self, request, *args, **kwargs):
        response = super().post(request, *args, **kwargs)
        messages.success(request, "You have been logged out.")
        return response


class BecomeASellerView(LoginRequiredMixin, View):
    def post(self, request, *args, **kwargs):
        seller_group, _ = Group.objects.get_or_create(name="Seller")

        if request.user.groups.filter(name="Seller").exists():
            messages.info(request, "You're already a seller.")
        else:
            request.user.groups.add(seller_group)
            messages.success(request, "You're now a Waxlist seller. Happy listing!")

        return redirect("core:home")

class ProfileDetailView(DetailView):
    model = UserModel
    template_name = "accounts/profile.html"
    context_object_name = "profile"
    slug_field = "username"
    slug_url_kwarg = "username"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        context["listings"] = self.object.listings.filter(
            status__in=[Listing.StatusChoices.ACTIVE, Listing.StatusChoices.HIDDEN]
        ).select_related("artist")
        return context

class EditProfileView(LoginRequiredMixin, UpdateView):
    model = UserModel
    form_class = AppUserChangeForm
    template_name = "accounts/edit_profile.html"

    def get_object(self, queryset=None):
        return self.request.user

    def get_success_url(self):
        return reverse(
            "accounts:detail",
            kwargs={"username": self.request.user.username}
        )
