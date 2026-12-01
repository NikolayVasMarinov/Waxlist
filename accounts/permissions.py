from django.apps import apps
from django.contrib.auth.management import create_permissions
from django.contrib.auth.models import Group, Permission


def create_groups(sender=None, **kwargs):
    for app_label in ("inquiries", "listings", "catalog"):
        app_config = apps.get_app_config(app_label)
        create_permissions(app_config, verbosity=0)

    collectors, _ = Group.objects.get_or_create(name="Collector")
    sellers, _ = Group.objects.get_or_create(name="Seller")

    # Collector permissions: manage inquiries
    collector_permissions = Permission.objects.filter(
        content_type__app_label="inquiries",
        codename__in=[
            "add_inquiry",
            "change_inquiry",
            "delete_inquiry",
            "view_inquiry",
        ],
    )

    collectors.permissions.add(*collector_permissions)

    # Seller permissions: manage artists and listings
    seller_models = [
        ("catalog", "artist"),
        ("listings", "listing"),
    ]

    for app_label, model_name in seller_models:
        permissions = Permission.objects.filter(
            content_type__app_label=app_label,
            codename__in=[
                f"add_{model_name}",
                f"change_{model_name}",
                f"delete_{model_name}",
                f"view_{model_name}",
            ],
        )

        sellers.permissions.add(*permissions)
