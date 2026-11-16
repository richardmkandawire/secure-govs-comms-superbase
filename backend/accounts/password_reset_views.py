from django.conf import settings
from django.contrib.auth.password_validation import validate_password
from django.contrib.auth.tokens import default_token_generator
from django.contrib.sessions.models import Session
from django.core.exceptions import ValidationError as DjangoValidationError
from django.core.mail import send_mail
from django.utils import timezone
from django.utils.encoding import force_bytes, force_str
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView

from audit.utils import log_event
from .models import User
from .password_policy import validate_password_policy, check_password_in_history, record_password_change


class PasswordResetRequestView(APIView):
    """Always returns 200 so it never reveals whether an email exists."""
    permission_classes = [AllowAny]
    authentication_classes = []
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "login"

    def post(self, request):
        email = str(request.data.get("email", "")).strip().lower()
        user = User.objects.filter(email__iexact=email, is_active=True).first()
        if user:
            uid = urlsafe_base64_encode(force_bytes(user.pk))
            token = default_token_generator.make_token(user)
            base = settings.FRONTEND_ORIGINS[0] if settings.FRONTEND_ORIGINS else "http://localhost:5173"
            link = f"{base}/reset-password?uid={uid}&token={token}"
            send_mail(
                "Reset your password",
                (
                    "We received a request to reset your password for the "
                    "Secure Digital Communication Platform.\n\n"
                    f"Click this link to choose a new password:\n\n{link}\n\n"
                    "If you did not ask for this, you can ignore this email."
                ),
                settings.DEFAULT_FROM_EMAIL,
                [user.email],
                fail_silently=True,
            )
            log_event(request, "password_reset_requested", user=user)
        return Response({"detail": "If that email is registered, a reset link has been sent."})


class PasswordResetConfirmView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        uidb64 = str(request.data.get("uid", "")).strip()
        token = str(request.data.get("token", "")).strip()
        new_password = str(request.data.get("new_password", ""))
        confirm = str(request.data.get("new_password_confirm", ""))

        if not uidb64 or not token:
            return Response({"detail": "This reset link is invalid."}, status=status.HTTP_400_BAD_REQUEST)

        if new_password != confirm:
            return Response({"detail": "Passwords do not match."}, status=status.HTTP_400_BAD_REQUEST)

        try:
            uid = force_str(urlsafe_base64_decode(uidb64))
            user = User.objects.get(pk=uid)
        except (User.DoesNotExist, ValueError, TypeError, OverflowError):
            user = None

        if user is None or not default_token_generator.check_token(user, token):
            return Response(
                {"detail": "This reset link is invalid or has expired."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # Validate against organization password policy
        is_valid, policy_error = validate_password_policy(new_password, user)
        if not is_valid:
            return Response({"detail": policy_error}, status=status.HTTP_400_BAD_REQUEST)

        # Check password history (prevent reuse)
        if check_password_in_history(user, user.make_password(new_password)):
            return Response(
                {"detail": "You cannot reuse a recent password. Please choose a different one."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            validate_password(new_password, user=user)
        except DjangoValidationError as e:
            return Response({"new_password": list(e.messages)}, status=status.HTTP_400_BAD_REQUEST)

        user.set_password(new_password)
        user.save(update_fields=["password"])

        # Record password change in history
        record_password_change(user, user.password)

        # Kill all other sessions (this is not a login, so nobody stays signed in)
        killed = 0
        for s in Session.objects.filter(expire_date__gt=timezone.now()).iterator():
            if s.get_decoded().get("_auth_user_id") == str(user.pk):
                s.delete()
                killed += 1

        log_event(request, "password_reset_completed", user=user, sessions_ended=killed)
        return Response({"detail": "Password reset. You can now sign in."})