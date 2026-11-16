from django.contrib import admin

from .models import NotificationPreference


@admin.register(NotificationPreference)
class NotificationPreferenceAdmin(admin.ModelAdmin):
    list_display = ("user", "messages_enabled", "account_updates_enabled", "updated_at")
    search_fields = ("user__username", "user__email")
