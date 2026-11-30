from django.contrib import admin
from django.contrib.auth import get_user_model
from django.contrib.auth.admin import UserAdmin

from accounts.forms import AppUserChangeForm, AppUserCreationForm

UserModel = get_user_model()

# Register your models here.
@admin.register(UserModel)
class AppUserAdmin(UserAdmin):
    form = AppUserChangeForm
    add_form = AppUserCreationForm
    fieldsets = UserAdmin.fieldsets + (
        ("Extra", {"fields": ("avatar", "bio", "city", "country")}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        (None, {"fields": ("email",)}),
    )