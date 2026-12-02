from django.contrib.auth.forms import UserCreationForm, UserChangeForm
from django.contrib.auth import get_user_model

from accounts.mixins import EmailExistsMixin

UserModel = get_user_model()


class AppUserCreationForm(EmailExistsMixin, UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = UserModel
        fields = ("username", "email", "password1", "password2")


class AppUserChangeForm(EmailExistsMixin, UserChangeForm):
    class Meta(UserChangeForm.Meta):
        model = UserModel
        fields = ("email", "first_name", "avatar", "bio", "city", "country")
