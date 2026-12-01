from django.apps import AppConfig
from django.db.models.signals import post_migrate


class AccountsConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "accounts"

    def ready(self):
        from .permissions import create_groups

        post_migrate.connect(
            create_groups,
            sender=self,
            dispatch_uid="accounts.create_groups",
        )
