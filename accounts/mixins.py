from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError

UserModel = get_user_model()

class EmailExistsMixin:
    def clean_email(self):
        email = self.cleaned_data["email"].lower()
        if UserModel.objects.filter(email__iexact=email).exclude(pk=self.instance.pk).exists():
            raise ValidationError("A user with this email already exists.")
        return email