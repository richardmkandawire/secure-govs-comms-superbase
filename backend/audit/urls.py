from django.urls import path

from .analytics_views import AnalyticsDashboardView, OrganizationAnalyticsView
from .security_views import (
    LoginAttemptListView,
    SecurityAlertListView,
    SecurityAlertUpdateView,
    SecurityDashboardView,
)

urlpatterns = [
    path("security/dashboard/", SecurityDashboardView.as_view()),
    path("security/alerts/", SecurityAlertListView.as_view()),
    path("security/alerts/<int:alert_id>/", SecurityAlertUpdateView.as_view()),
    path("security/login-attempts/", LoginAttemptListView.as_view()),
    path("analytics/dashboard/", AnalyticsDashboardView.as_view()),
    path("analytics/organizations/<int:org_id>/", OrganizationAnalyticsView.as_view()),
]
