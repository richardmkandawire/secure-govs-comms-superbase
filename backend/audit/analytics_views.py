from django.utils import timezone
from django.db.models import Count, Sum, Q
from datetime import timedelta, date
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated

from accounts.permissions import IsAdminRole, module_permission
from accounts.models import User, UserSession
from messaging.models import Message, Conversation, Attachment
from files.models import SharedFile
from .models import UsageMetric, LoginAttempt


class AnalyticsDashboardView(APIView):
    permission_classes = [IsAuthenticated, IsAdminRole, module_permission("analytics")]

    def get(self, request):
        """Get analytics dashboard metrics."""
        now = timezone.now()
        today = now.date()
        last_7d = today - timedelta(days=7)
        last_30d = today - timedelta(days=30)

        # User metrics
        total_users = User.objects.filter(is_active=True).count()
        new_users_7d = User.objects.filter(
            date_joined__date__gte=last_7d,
            is_active=True
        ).count()
        new_users_30d = User.objects.filter(
            date_joined__date__gte=last_30d,
            is_active=True
        ).count()

        # Message metrics
        total_messages = Message.objects.count()
        messages_7d = Message.objects.filter(created_at__date__gte=last_7d).count()
        messages_30d = Message.objects.filter(created_at__date__gte=last_30d).count()

        # Conversation metrics
        total_conversations = Conversation.objects.count()
        conversations_7d = Conversation.objects.filter(created_at__date__gte=last_7d).count()

        # File metrics
        total_files = Attachment.objects.count()
        total_storage_bytes = Attachment.objects.aggregate(total=Sum('size'))['total'] or 0
        total_storage_gb = total_storage_bytes / (1024 ** 3)

        # Login metrics
        logins_7d = LoginAttempt.objects.filter(
            created_at__date__gte=last_7d,
            success=True
        ).count()
        logins_30d = LoginAttempt.objects.filter(
            created_at__date__gte=last_30d,
            success=True
        ).count()

        # Active sessions
        active_sessions = UserSession.objects.filter(is_active=True).count()

        # Daily active users (last 7 days)
        daily_active_users = []
        for i in range(7):
            day = last_7d + timedelta(days=i)
            dau = LoginAttempt.objects.filter(
                created_at__date=day,
                success=True
            ).values('user').distinct().count()
            daily_active_users.append({
                "date": day.strftime("%Y-%m-%d"),
                "count": dau
            })

        # Messages by day (last 7 days)
        messages_by_day = []
        for i in range(7):
            day = last_7d + timedelta(days=i)
            count = Message.objects.filter(created_at__date=day).count()
            messages_by_day.append({
                "date": day.strftime("%Y-%m-%d"),
                "count": count
            })

        return Response({
            "users": {
                "total": total_users,
                "new_7d": new_users_7d,
                "new_30d": new_users_30d,
            },
            "messages": {
                "total": total_messages,
                "last_7d": messages_7d,
                "last_30d": messages_30d,
            },
            "conversations": {
                "total": total_conversations,
                "new_7d": conversations_7d,
            },
            "files": {
                "total": total_files,
                "storage_gb": round(total_storage_gb, 2),
            },
            "logins": {
                "last_7d": logins_7d,
                "last_30d": logins_30d,
            },
            "sessions": {
                "active": active_sessions,
            },
            "trends": {
                "daily_active_users": daily_active_users,
                "messages_by_day": messages_by_day,
            },
        })


class OrganizationAnalyticsView(APIView):
    permission_classes = [IsAuthenticated, module_permission("analytics")]

    def get(self, request, org_id):
        """Get analytics for a specific organization."""
        from accounts.models import Organization, OrganizationMember

        # Check if user is member of the organization
        try:
            membership = OrganizationMember.objects.get(
                organization_id=org_id,
                user=request.user,
                status=OrganizationMember.MemberStatus.ACTIVE
            )
        except OrganizationMember.DoesNotExist:
            return Response({"detail": "Not a member of this organization"}, status=status.HTTP_403_FORBIDDEN)

        if membership.role not in [OrganizationMember.OrgRole.OWNER, OrganizationMember.OrgRole.ADMIN]:
            return Response({"detail": "Insufficient permissions"}, status=status.HTTP_403_FORBIDDEN)

        now = timezone.now()
        today = now.date()
        last_7d = today - timedelta(days=7)
        last_30d = today - timedelta(days=30)

        org = membership.organization

        # Get all members of the organization
        member_ids = OrganizationMember.objects.filter(
            organization=org,
            status=OrganizationMember.MemberStatus.ACTIVE
        ).values_list('user_id', flat=True)

        # Organization user metrics
        total_members = len(member_ids)
        new_members_7d = OrganizationMember.objects.filter(
            organization=org,
            joined_at__date__gte=last_7d,
            status=OrganizationMember.MemberStatus.ACTIVE
        ).count()

        # Message metrics (messages sent by org members)
        org_messages_7d = Message.objects.filter(
            sender_id__in=member_ids,
            created_at__date__gte=last_7d
        ).count()
        org_messages_30d = Message.objects.filter(
            sender_id__in=member_ids,
            created_at__date__gte=last_30d
        ).count()

        # File metrics
        org_files = SharedFile.objects.filter(
            owner_id__in=member_ids, is_deleted=False
        ).count()
        org_storage_bytes = SharedFile.objects.filter(
            owner_id__in=member_ids, is_deleted=False
        ).aggregate(total=Sum('size'))['total'] or 0
        org_storage_gb = org_storage_bytes / (1024 ** 3)

        # Login metrics
        org_logins_7d = LoginAttempt.objects.filter(
            user_id__in=member_ids,
            created_at__date__gte=last_7d,
            success=True
        ).count()

        # Active sessions
        org_active_sessions = UserSession.objects.filter(
            user_id__in=member_ids,
            is_active=True
        ).count()

        return Response({
            "organization": {
                "id": org.id,
                "name": org.name,
                "plan": org.plan,
                "max_users": org.max_users,
                "max_storage_gb": org.max_storage_gb,
            },
            "members": {
                "total": total_members,
                "new_7d": new_members_7d,
                "usage_percent": round((total_members / org.max_users) * 100, 1) if org.max_users > 0 else 0,
            },
            "messages": {
                "last_7d": org_messages_7d,
                "last_30d": org_messages_30d,
            },
            "files": {
                "total": org_files,
                "storage_gb": round(org_storage_gb, 2),
                "storage_usage_percent": round((org_storage_gb / org.max_storage_gb) * 100, 1) if org.max_storage_gb > 0 else 0,
            },
            "logins": {
                "last_7d": org_logins_7d,
            },
            "sessions": {
                "active": org_active_sessions,
            },
        })
