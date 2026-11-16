from django.contrib import admin
from .models import AuditLog, SecurityAlert, LoginAttempt, UsageMetric


@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    list_display = ("created_at", "action", "user", "username_attempted", "ip_address")
    list_filter = ("action",)
    search_fields = ("username_attempted", "user__username", "ip_address")

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(SecurityAlert)
class SecurityAlertAdmin(admin.ModelAdmin):
    list_display = ("title", "severity", "status", "alert_type", "created_at")
    list_filter = ("severity", "status", "alert_type")
    search_fields = ("title", "description")
    readonly_fields = ("created_at",)


@admin.register(LoginAttempt)
class LoginAttemptAdmin(admin.ModelAdmin):
    list_display = ("username", "ip_address", "success", "created_at")
    list_filter = ("success", "created_at")
    search_fields = ("username", "ip_address")
    readonly_fields = ("created_at",)


@admin.register(UsageMetric)
class UsageMetricAdmin(admin.ModelAdmin):
    list_display = ("metric_type", "value", "organization", "user", "date")
    list_filter = ("metric_type", "date")
    search_fields = ("organization__name", "user__username")
    readonly_fields = ("created_at",)