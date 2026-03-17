"""Django app configuration for policies."""

from django.apps import AppConfig


class PoliciesConfig(AppConfig):
    """Configure the policies app."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.policies"
    verbose_name = "Policies"
