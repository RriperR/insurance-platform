"""Регистрация админ-моделей для products."""

from typing import TYPE_CHECKING

from django.contrib import admin

from apps.products.models import InsuranceProduct

if TYPE_CHECKING:
    ProductModelAdminBase = admin.ModelAdmin[InsuranceProduct]
else:
    ProductModelAdminBase = admin.ModelAdmin

@admin.register(InsuranceProduct)
class InsuranceProductAdmin(ProductModelAdminBase):
    """Настройки админки для страховых продуктов."""

    list_display = ("id", "title", "category", "base_price", "duration_months", "is_active")
    list_filter = ("is_active", "category")
    search_fields = ("title", "description", "category")
    ordering = ("id",)
