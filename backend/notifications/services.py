from messaging.models import Notification

from .models import NotificationPreference


def create_notification(user, kind, payload=None):
    preference_field = {
        Notification.Kind.MESSAGE: "messages_enabled",
        Notification.Kind.APPROVED: "account_updates_enabled",
        Notification.Kind.REJECTED: "account_updates_enabled",
    }.get(kind)

    if preference_field:
        preferences = NotificationPreference.objects.filter(user=user).first()
        if preferences is not None and not getattr(preferences, preference_field):
            return None

    return Notification.objects.create(user=user, kind=kind, payload=payload or {})
