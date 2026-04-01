from django.contrib import admin

from tester.models import TestRun


@admin.register(TestRun)
class TestRunAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "url",
        "status",
        "total_requests",
        "success",
        "fail",
        "scenario",
        "chaos_enabled",
        "created_at",
    )
    list_filter = ("status", "chaos_enabled")
    search_fields = ("url", "scenario")
    readonly_fields = ("created_at",)
