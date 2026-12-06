from django.urls import path, include

from accounts.views import UserRegisterView, UserLoginView, UserLogoutView, BecomeASellerView, ProfileDetailView, \
    EditProfileView, AccountPasswordChangeView, AccountPasswordChangeDoneView

app_name = "accounts"

urlpatterns = [
    path("register/", UserRegisterView.as_view(), name="register"),
    path("login/", UserLoginView.as_view(), name="login"),
    path("logout/", UserLogoutView.as_view(), name="logout"),
    path("become-seller/", BecomeASellerView.as_view(), name="become_seller"),
    path("profile/", include([
        path("edit/", EditProfileView.as_view(), name="edit"),
        path("password/change/", include([
            path("", AccountPasswordChangeView.as_view(), name="password_change"),
            path("done/", AccountPasswordChangeDoneView.as_view(), name="password_change_done")
        ])),
        path("<str:username>/", ProfileDetailView.as_view(), name="detail"),
    ]))
]