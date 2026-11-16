from django.utils import timezone
from django.db.models import Count, Q
from datetime import timedelta
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated

from accounts.permissions import IsAdminRole, module_permission
from .models import SecurityAlert, LoginAttempt


class SecurityDashboardView(APIView):
    permission_classes = [IsAuthenticated, IsAdminRole, module_permission("security")]

    def get(self, request):
        """Get security dashboard metrics."""
        now = timezone.now()
        last_24h = now - timedelta(hours=24)
        last_7d = now - timedelta(days=7)

        # Security alerts
        open_alerts = SecurityAlert.objects.filter(status=SecurityAlert.Status.OPEN).count()
        critical_alerts = SecurityAlert.objects.filter(
            severity=SecurityAlert.Severity.CRITICAL,
            status=SecurityAlert.Status.OPEN
        ).count()
        high_alerts = SecurityAlert.objects.filter(
            severity=SecurityAlert.Severity.HIGH,
            status=SecurityAlert.Status.OPEN
        ).count()

        # Login statistics
        total_logins_24h = LoginAttempt.objects.filter(created_at__gte=last_24h).count()
        failed_logins_24h = LoginAttempt.objects.filter(
            created_at__gte=last_24h,
            success=False
        ).count()
        success_logins_24h = total_logins_24h - failed_logins_24h

        # Brute force detection (multiple failed attempts from same IP)
        suspicious_ips = (
            LoginAttempt.objects
            .filter(created_at__gte=last_24h, success=False)
            .values('ip_address')
            .annotate(attempts=Count('id'))
            .filter(attempts__gte=5)
            .count()
        )

        # Recent alerts
        recent_alerts = SecurityAlert.objects.select_related('user', 'resolved_by').order_by('-created_at')[:10]
        alerts_data = [{
            "id": a.id,
            "title": a.title,
            "severity": a.severity,
            "status": a.status,
            "alert_type": a.alert_type,
            "user": a.user.username if a.user else None,
            "ip_address": str(a.ip_address) if a.ip_address else None,
            "created_at": a.created_at.isoformat(),
            "resolved_at": a.resolved_at.isoformat() if a.resolved_at else None,
            "resolved_by": a.resolved_by.username if a.resolved_by else None,
        } for a in recent_alerts]

        # Failed login trends (last 7 days)
        failed_logins_by_day = []
        for i in range(7):
            day_start = last_7d + timedelta(days=i)
            day_end = day_start + timedelta(days=1)
            count = LoginAttempt.objects.filter(
                created_at__gte=day_start,
                created_at__lt=day_end,
                success=False
            ).count()
            failed_logins_by_day.append({
                "date": day_start.strftime("%Y-%m-%d"),
                "count": count
            })

        return Response({
            "alerts": {
                "open": open_alerts,
                "critical": critical_alerts,
                "high": high_alerts,
            },
            "logins": {
                "total_24h": total_logins_24h,
                "failed_24h": failed_logins_24h,
                "success_24h": success_logins_24h,
                "suspicious_ips": suspicious_ips,
            },
            "recent_alerts": alerts_data,
            "failed_logins_trend": failed_logins_by_day,
        })


class SecurityAlertListView(APIView):
    permission_classes = [IsAuthenticated, IsAdminRole, module_permission("security")]

    def get(self, request):
        """List all security alerts with filtering."""
        status_filter = request.query_params.get("status")
        severity_filter = request.query_params.get("severity")
        limit = int(request.query_params.get("limit", 50))

        alerts = SecurityAlert.objects.select_related('user', 'resolved_by')

        if status_filter:
            alerts = alerts.filter(status=status_filter)
        if severity_filter:
            alerts = alerts.filter(severity=severity_filter)

        alerts = alerts.order_by("-created_at")[:limit]

        data = [{
            "id": a.id,
            "title": a.title,
            "description": a.description,
            "severity": a.severity,
            "status": a.status,
            "alert_type": a.alert_type,
            "user": a.user.username if a.user else None,
            "ip_address": str(a.ip_address) if a.ip_address else None,
            "metadata": a.metadata,
            "created_at": a.created_at.isoformat(),
            "resolved_at": a.resolved_at.isoformat() if a.resolved_at else None,
            "resolved_by": a.resolved_by.username if a.resolved_by else None,
        } for a in alerts]

        return Response(data)


class SecurityAlertUpdateView(APIView):
    permission_classes = [IsAuthenticated, IsAdminRole, module_permission("security")]

    def patch(self, request, alert_id):
        """Update security alert status."""
        try:
            alert = SecurityAlert.objects.get(id=alert_id)
        except SecurityAlert.DoesNotExist:
            return Response({"detail": "Alert not found"}, status=status.HTTP_404_NOT_FOUND)

        new_status = request.data.get("status")
        if new_status and new_status in [choice[0] for choice in SecurityAlert.Status.choices]:
            alert.status = new_status
            if new_status == SecurityAlert.Status.RESOLVED:
                alert.resolved_at = timezone.now()
                alert.resolved_by = request.user
            alert.save()

        return Response({"detail": "Alert updated"})


class LoginAttemptListView(APIView):
    permission_classes = [IsAuthenticated, IsAdminRole, module_permission("security")]

    def get(self, request):
        """List login attempts with filtering."""
        limit = int(request.query_params.get("limit", 100))
        success_filter = request.query_params.get("success")
        ip_filter = request.query_params.get("ip_address")

        attempts = LoginAttempt.objects.select_related('user')

        if success_filter is not None:
            attempts = attempts.filter(success=success_filter.lower() == "true")
        if ip_filter:
            attempts = attempts.filter(ip_address=ip_filter)

        attempts = attempts.order_by("-created_at")[:limit]

        data = [{
            "id": a.id,
            "username": a.username,
            "ip_address": str(a.ip_address),
            "user_agent": a.user_agent,
            "success": a.success,
            "user": a.user.username if a.user else None,
            "created_at": a.created_at.isoformat(),
        } for a in attempts]

        return Response(data)
