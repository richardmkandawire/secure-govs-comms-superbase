from datetime import timedelta

from django.db.models import Count
from django.db.models.functions import TruncDate
from django.utils import timezone
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from audit.models import AuditLog
from .models import User
from .permissions import IsAdminRole


def _daily(qs, days=30, date_field="created_at"):
    since = timezone.now() - timedelta(days=days)
    rows = (
        qs.filter(**{f"{date_field}__gte": since, f"{date_field}__isnull": False})
        .annotate(day=TruncDate(date_field))
        .values("day").annotate(count=Count("id"))
        .order_by("day")
    )
    # Safely skip any rows where the date couldn't be parsed
    return [
        {"day": r["day"].isoformat(), "count": r["count"]}
        for r in rows if r["day"] is not None
    ]


class AdminAnalyticsView(APIView):
    permission_classes = [IsAdminRole]

    def get(self, request):
        import traceback
        try:
            days = max(1, min(int(request.query_params.get("days", 30)), 90))
        except ValueError:
            days = 30

        try:
            logins = AuditLog.objects.filter(action="login_password_ok")
            failures = AuditLog.objects.filter(action="login_failed")
            mfa = AuditLog.objects.filter(action="mfa_success")
            mfa_fail = AuditLog.objects.filter(action="mfa_failed")
            regs = User.objects.all()

            top_users = (
                AuditLog.objects
                .filter(action="login_password_ok", user__isnull=False)
                .values("user__username")
                .annotate(count=Count("id"))
                .order_by("-count")[:10]
            )

            return Response({
                "logins_daily": _daily(logins, days, "created_at"),
                "login_failures_daily": _daily(failures, days, "created_at"),
                "mfa_success_daily": _daily(mfa, days, "created_at"),
                "mfa_failures_daily": _daily(mfa_fail, days, "created_at"),
                "registrations_daily": _daily(regs, days, "date_joined"),
                "top_users_by_logins": [
                    {"username": r["user__username"], "count": r["count"]} for r in top_users
                ],
            })
        except Exception as e:
            tb = traceback.format_exc()
            print("[ANALYTICS ERROR] " + tb)
            return Response(
                {
                    "detail": f"Analytics error: {type(e).__name__}: {e}",
                    "traceback": tb.splitlines()[-10:],
                },
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )