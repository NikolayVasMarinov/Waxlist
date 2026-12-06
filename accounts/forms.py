from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import get_user_model

from accounts.mixins import EmailExistsMixin

UserModel = get_user_model()


class AppUserCreationForm(EmailExistsMixin, UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = UserModel
        fields = ("username", "email", "password1", "password2")


class AppUserChangeForm(EmailExistsMixin, forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["username"].disabled = True

    class Meta:
        model = UserModel
        fields = ("email", "first_name", "avatar", "bio", "city", "country", "username")
        widgets = {
            "bio": forms.Textarea(attrs={"placeholder": "Tell other collectors about yourself"}),
        }
        help_texts = {
            "first_name": "What other users see."
        }
