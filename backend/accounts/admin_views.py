from django.db.models import Exists, OuterRef, Q
from django.shortcuts import get_object_or_404
from django_otp.plugins.otp_totp.models import TOTPDevice
from rest_framework import serializers, status
from rest_framework.response import Response
from rest_framework.views import APIView

from audit.models import AuditLog
from audit.utils import log_event
from notifications.services import create_notification
from .mfa import mfa_methods, terminate_sessions
from .models import Department, FaceTemplate, Passkey, User
from .permissions import IsAdminRole
from .serializers import DepartmentSerializer

Status = User.ApprovalStatus


class AdminUserSerializer(serializers.ModelSerializer):
    methods = serializers.SerializerMethodField()
    department = serializers.CharField(source="department.name", read_only=True)

    class Meta:
        model = User
        fields = ("id", "username", "first_name", "last_name", "email", "department",
                  "role", "approval_status", "is_active", "date_joined", "methods")
        read_only_fields = fields

    def get_methods(self, user):
        return mfa_methods(user)


def role_from(request):
    role = request.data.get("role")
    return role if role in User.Role.values else None


class AdminSummaryView(APIView):
    permission_classes = [IsAdminRole]

    def get(self, request):
        active = User.objects.filter(is_active=True, approval_status=Status.APPROVED)
        without = active.annotate(
            t=Exists(TOTPDevice.objects.filter(user=OuterRef("pk"), confirmed=True)),
            p=Exists(Passkey.objects.filter(user=OuterRef("pk"), confirmed=True)),
            f=Exists(FaceTemplate.objects.filter(user=OuterRef("pk"), confirmed=True)),
        ).filter(t=False, p=False, f=False)
        return Response({
            "pending_registrations": User.objects.filter(approval_status=Status.PENDING).count(),
            "active_users": active.count(),
            "without_second_step": without.count(),
            "by_role": {r: active.filter(role=r).count() for r in User.Role.values},
        })


class AdminUserListView(APIView):
    permission_classes = [IsAdminRole]

    def get(self, request):
        qs = User.objects.all().order_by("-date_joined")
        wanted = request.query_params.get("status")
        if wanted in Status.values:
            qs = qs.filter(approval_status=wanted)
        q = request.query_params.get("q", "").strip()
        if q:
            qs = qs.filter(Q(username__icontains=q) | Q(first_name__icontains=q)
                           | Q(last_name__icontains=q) | Q(email__icontains=q))
        return Response(AdminUserSerializer(qs[:200], many=True).data)


class AdminUserDetailView(APIView):
    permission_classes = [IsAdminRole]

    def patch(self, request, user_id):
        target = get_object_or_404(User, pk=user_id)
        if target.pk == request.user.pk:
            return Response({"detail": "You cannot change your own account here."},
                            status=status.HTTP_400_BAD_REQUEST)
        changes = {}
        if "role" in request.data:
            role = role_from(request)
            if role is None:
                return Response({"detail": "Invalid role."}, status=status.HTTP_400_BAD_REQUEST)
            changes["role"] = role
        if "is_active" in request.data:
            if not isinstance(request.data["is_active"], bool):
                return Response({"detail": "is_active must be true or false."},
                                status=status.HTTP_400_BAD_REQUEST)
            if target.approval_status != Status.APPROVED:
                return Response({"detail": "Approve the registration first."},
                                status=status.HTTP_400_BAD_REQUEST)
            changes["is_active"] = request.data["is_active"]
        if not changes:
            return Response({"detail": "Nothing to change."}, status=status.HTTP_400_BAD_REQUEST)
        for field, value in changes.items():
            setattr(target, field, value)
        target.save(update_fields=list(changes))
        if changes.get("is_active") is False:
            terminate_sessions(target)
        log_event(request, "user_updated", user=request.user,
                  target_username=target.username, **changes)
        return Response(AdminUserSerializer(target).data)


class AdminApproveView(APIView):
    permission_classes = [IsAdminRole]

    def post(self, request, user_id):
        target = get_object_or_404(User, pk=user_id)
        role = role_from(request)
        if role is None:
            return Response({"detail": "Choose a role."}, status=status.HTTP_400_BAD_REQUEST)
        if target.approval_status == Status.APPROVED:
            return Response({"detail": "Already approved."}, status=status.HTTP_400_BAD_REQUEST)
        target.approval_status, target.is_active, target.role = Status.APPROVED, True, role
        target.email_verified = True  # Auto-verify email on approval
        target.save(update_fields=["approval_status", "is_active", "role", "email_verified"])

        create_notification(
            user=target,
            kind="approved",
            payload={"role": role, "by": request.user.username},
        )

        log_event(request, "registration_approved", user=request.user,
                  target_username=target.username, role=role)
        return Response(AdminUserSerializer(target).data)


class AdminRejectView(APIView):
    permission_classes = [IsAdminRole]

    def post(self, request, user_id):
        target = get_object_or_404(User, pk=user_id)
        if target.approval_status != Status.PENDING:
            return Response({"detail": "Only pending registrations can be rejected."},
                            status=status.HTTP_400_BAD_REQUEST)
        target.approval_status, target.is_active = Status.REJECTED, False
        target.save(update_fields=["approval_status", "is_active"])

        create_notification(
            user=target,
            kind="rejected",
            payload={"by": request.user.username},
        )

        log_event(request, "registration_rejected", user=request.user, target_username=target.username)
        return Response(AdminUserSerializer(target).data)


class AdminAuditView(APIView):
    permission_classes = [IsAdminRole]

    def get(self, request):
        import traceback
        try:
            qs = AuditLog.objects.select_related("user").order_by("-created_at", "-id")
            action = request.query_params.get("action", "").strip()
            if action:
                qs = qs.filter(action=action)
            q = request.query_params.get("q", "").strip()
            if q:
                qs = qs.filter(Q(user__username__icontains=q) | Q(username_attempted__icontains=q)
                               | Q(ip_address__icontains=q))
            try:
                limit = max(1, min(int(request.query_params.get("limit", 100)), 200))
            except ValueError:
                limit = 100
            return Response([
                {"id": e.id, "created_at": e.created_at, "action": e.action,
                 "user": e.user.username if e.user else "", "username_attempted": e.username_attempted,
                 "ip_address": e.ip_address, "detail": e.detail}
                for e in qs[:limit]
            ])
        except Exception as e:
            tb = traceback.format_exc()
            print("[AUDIT ERROR] " + tb)
            return Response(
                {
                    "detail": f"Audit log error: {type(e).__name__}: {e}",
                    "traceback": tb.splitlines()[-10:],
                },
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )


class AdminDepartmentListCreateView(APIView):
    permission_classes = [IsAdminRole]

    def get(self, request):
        return Response(DepartmentSerializer(Department.objects.all(), many=True).data)

    def post(self, request):
        name = str(request.data.get("name", "")).strip()
        code = str(request.data.get("code", "")).strip()
        if not name:
            return Response({"detail": "Name is required."}, status=status.HTTP_400_BAD_REQUEST)
        if Department.objects.filter(name__iexact=name).exists():
            return Response({"detail": "Department already exists."}, status=status.HTTP_400_BAD_REQUEST)
        
        dept = Department.objects.create(name=name, code=code)
        return Response(DepartmentSerializer(dept).data, status=status.HTTP_201_CREATED)


class AdminDepartmentDetailView(APIView):
    permission_classes = [IsAdminRole]

    def delete(self, request, pk):
        dept = get_object_or_404(Department, pk=pk)
        dept.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)