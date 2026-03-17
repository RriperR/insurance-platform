"""Конфигурация Django-приложения продуктов."""

from django.apps import AppConfig


class ProductsConfig(AppConfig):
    """Конфигурация приложения страховых продуктов."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.products"
    verbose_name = "Products"
