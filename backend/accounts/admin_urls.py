from django.urls import path

from .admin_analytics import AdminAnalyticsView
from .admin_views import (
    AdminApproveView, AdminAuditView, AdminDepartmentDetailView, 
    AdminDepartmentListCreateView, AdminRejectView, AdminSummaryView, 
    AdminUserDetailView, AdminUserListView,
)

urlpatterns = [
    path("summary/", AdminSummaryView.as_view()),
    path("users/", AdminUserListView.as_view()),
    path("users/<int:user_id>/", AdminUserDetailView.as_view()),
    path("users/<int:user_id>/approve/", AdminApproveView.as_view()),
    path("users/<int:user_id>/reject/", AdminRejectView.as_view()),
    path("audit/", AdminAuditView.as_view()),
    path("analytics/", AdminAnalyticsView.as_view()),
    path("departments/", AdminDepartmentListCreateView.as_view()),
    path("departments/<int:pk>/", AdminDepartmentDetailView.as_view()),
]