from django.contrib import admin

from chaos.models import ChaosConfig


@admin.register(ChaosConfig)
class ChaosConfigAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "is_active",
        "delay_probability",
        "failure_probability",
        "min_delay",
        "max_delay",
    )
    list_filter = ("is_active",)
