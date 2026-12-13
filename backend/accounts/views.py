from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.backends import ModelBackend
from django.middleware.csrf import get_token
from django_otp import DEVICE_ID_SESSION_KEY
from rest_framework import status
from rest_framework.parsers import FormParser, JSONParser, MultiPartParser
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken

from audit.utils import end_session, log_event, record_login_attempt, record_session
from .mfa import mfa_grace_deadline, mfa_policy, mfa_state
from .models import Department, User
from .permissions import IsStaffOrAbove
from .serializers import ProfileUpdateSerializer, RegisterSerializer


def _safe_authenticate(request, username, password):
    """Pass request=request so axes works if re-enabled later. Never raises."""
    try:
        return authenticate(request=request, username=username, password=password)
    except Exception as e:
        print(f"[AUTHENTICATE ERROR] {type(e).__name__}: {e}")
    try:
        return ModelBackend().authenticate(request=request, username=username, password=password)
    except Exception as e:
        print(f"[MODELBACKEND ERROR] {type(e).__name__}: {e}")
    return None


def _mfa_methods(user):
    try:
        from .mfa import mfa_methods
        return mfa_methods(user)
    except Exception:
        return []


def _serialize_me(request, user):
    deadline = mfa_grace_deadline(mfa_policy())
    is_verified = getattr(user, "is_verified", None)
    verified = bool(callable(is_verified) and is_verified())
    return {
        "id": user.id,
        "username": user.username,
        "email": user.email,
        "first_name": user.first_name,
        "last_name": user.last_name,
        "profile_picture": user.profile_picture.url if user.profile_picture else None,
        "role": getattr(user, "role", None),
        "approval_status": getattr(user, "approval_status", None),
        "clearance_level": getattr(user, "clearance_level", None),
        "department": user.department.name if getattr(user, "department", None) else "",
        "department_id": user.department_id,
        "is_active": user.is_active,
        "mfa": mfa_state(user, verified),
        "methods": _mfa_methods(user),
        "email_verified": getattr(user, "email_verified", True),
        "grace_until": deadline.isoformat() if deadline else None,
    }


def _approval_error(user):
    if user.approval_status == User.ApprovalStatus.REJECTED:
        return "Your registration was not approved."
    if user.approval_status != User.ApprovalStatus.APPROVED or not user.is_active:
        return "Your account is awaiting administrator approval."
    return None


class CsrfView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request):
        return Response({"csrfToken": get_token(request)})


class RegisterView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        try:
            user = serializer.save()
            log_event(request, "registration_submitted", user=user)
            return Response(
                {
                    "message": "Account created successfully.",
                    "user": {
                        "id": user.id,
                        "username": user.username,
                        "email": user.email,
                    },
                },
                status=status.HTTP_201_CREATED,
            )
        except Exception as e:
            import traceback
            traceback.print_exc()
            return Response(
                {"detail": f"Registration failed: {type(e).__name__}: {e}"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )


class LoginView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        import traceback
        try:
            username = request.data.get("username")
            password = request.data.get("password")

            if not username or not password:
                return Response(
                    {"detail": "Username and password are required."},
                    status=status.HTTP_400_BAD_REQUEST,
                )

            user = _safe_authenticate(request, username, password)

            if user is None:
                log_event(request, "login_failed", username_attempted=username)
                record_login_attempt(request, username, success=False)
                return Response(
                    {"detail": "Invalid username or password."},
                    status=status.HTTP_401_UNAUTHORIZED,
                )

            approval_error = _approval_error(user)
            if approval_error:
                action = (
                    "login_blocked_rejected"
                    if user.approval_status == User.ApprovalStatus.REJECTED
                    else "login_blocked_pending_approval"
                )
                log_event(request, action, user=user)
                return Response({"detail": approval_error}, status=status.HTTP_403_FORBIDDEN)

            if hasattr(user, "email_verified") and not user.email_verified:
                log_event(request, "login_blocked_unverified", user=user)
                return Response(
                    {
                        "detail": "Please verify your email first.",
                        "needs_email_verification": True,
                    },
                    status=status.HTTP_403_FORBIDDEN,
                )

            log_event(request, "login_password_ok", user=user)
            request.session.pop(DEVICE_ID_SESSION_KEY, None)
            login(request, user)
            record_login_attempt(request, user.username, success=True, user=user)
            record_session(request, user)

            refresh = RefreshToken.for_user(user)
            deadline = mfa_grace_deadline(mfa_policy())

            return Response(
                {
                    "message": "Login successful.",
                    "access": str(refresh.access_token),
                    "refresh": str(refresh),
                    "id": user.id,
                    "username": user.username,
                    "email": user.email,
                    "first_name": user.first_name,
                    "last_name": user.last_name,
                    "profile_picture": user.profile_picture.url if user.profile_picture else None,
                    "role": getattr(user, "role", None),
                    "mfa": mfa_state(user, False),
                    "methods": _mfa_methods(user),
                    "email_verified": getattr(user, "email_verified", True),
                    "grace_until": deadline.isoformat() if deadline else None,
                },
                status=status.HTTP_200_OK,
            )
        except Exception as e:
            tb = traceback.format_exc()
            print("[LOGIN 500] " + tb)
            return Response(
                {
                    "detail": f"Login failed: {type(e).__name__}: {e}",
                    "traceback": tb.splitlines()[-10:],
                },
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )


class LogoutView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        try:
            log_event(request, "logout", user=request.user)
            end_session(request)
        except Exception:
            pass
        logout(request)
        return Response({"detail": "Logged out."})


class MeView(APIView):
    permission_classes = [IsAuthenticated]
    parser_classes = [JSONParser, FormParser, MultiPartParser]

    def get(self, request):
        approval_error = _approval_error(request.user)
        if approval_error:
            log_event(request, "session_blocked_unapproved", user=request.user)
            end_session(request)
            logout(request)
            return Response({"detail": approval_error}, status=status.HTTP_403_FORBIDDEN)
        return Response(_serialize_me(request, request.user))

    def _update(self, request, partial):
        serializer = ProfileUpdateSerializer(
            request.user,
            data=request.data,
            partial=partial,
            context={"request": request},
        )
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        user = serializer.save()
        log_event(request, "profile_updated", user=user)
        return Response(_serialize_me(request, user), status=status.HTTP_200_OK)

    def patch(self, request):
        return self._update(request, partial=True)

    def put(self, request):
        return self._update(request, partial=False)


class UserDirectoryView(APIView):
    permission_classes = [IsStaffOrAbove]

    def get(self, request):
        from django.db.models import Q

        qs = User.objects.filter(is_active=True).exclude(pk=request.user.pk)
        qs = qs.filter(role__in=[User.Role.ADMIN, User.Role.DEPT_HEAD, User.Role.STAFF])

        q = request.query_params.get("q", "").strip()
        if q:
            qs = qs.filter(
                Q(username__icontains=q)
                | Q(first_name__icontains=q)
                | Q(last_name__icontains=q)
                | Q(email__icontains=q)
            )

        data = [
            {
                "id": u.id,
                "username": u.username,
                "first_name": u.first_name,
                "last_name": u.last_name,
                "department": u.department.name if u.department else "",
                "profile_picture": u.profile_picture.url if u.profile_picture else None,
            }
            for u in qs[:100]
        ]
        return Response(data)


class DepartmentListView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        return Response(
            [{"id": d.id, "name": d.name, "code": d.code} for d in Department.objects.all()]
        )