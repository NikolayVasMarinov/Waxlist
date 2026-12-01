from django.urls import path, include

from accounts.views import UserRegisterView, UserLoginView, UserLogoutView, BecomeASellerView, ProfileDetailView, \
    EditProfileView

app_name = "accounts"

urlpatterns = [
    path("register/", UserRegisterView.as_view(), name="register"),
    path("login/", UserLoginView.as_view(), name="login"),
    path("logout/", UserLogoutView.as_view(), name="logout"),
    path("become-seller/", BecomeASellerView.as_view(), name="become_seller"),
    path("profile/", include([
        path("edit/", EditProfileView.as_view(), name="edit"),
        path("<str:username>/", ProfileDetailView.as_view(), name="detail"),
    ]))
]