from django.urls import path

from .api_views import (
    NotificationListView,
    NotificationMarkReadView,
    NotificationPreferenceView,
)

urlpatterns = [
    path("", NotificationListView.as_view(), name="notification-list"),
    path("read/", NotificationMarkReadView.as_view(), name="notification-read"),
    path("preferences/", NotificationPreferenceView.as_view(), name="notification-preferences"),
]
