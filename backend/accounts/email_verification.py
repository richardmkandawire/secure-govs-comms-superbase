"""Email verification helpers and views."""
from datetime import timedelta

from django.conf import settings
from django.contrib.auth.tokens import default_token_generator
from django.core.mail import send_mail
from django.utils import timezone
from django.utils.encoding import force_bytes, force_str
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView

from audit.utils import log_event
from .models import User

VERIFICATION_RESEND_SECONDS = 60


def send_verification_email(request, user):
    """Build a signed link and email it. Returns True if sent."""
    uid = urlsafe_base64_encode(force_bytes(user.pk))
    token = default_token_generator.make_token(user)
    base = settings.FRONTEND_ORIGINS[0] if settings.FRONTEND_ORIGINS else "http://localhost:5173"
    link = f"{base}/verify-email?uid={uid}&token={token}"
    send_mail(
        "Verify your email",
        (
            "Welcome to the Secure Digital Communication Platform.\n\n"
            f"Please confirm your email address by visiting this link:\n\n{link}\n\n"
            "If you did not create this account, you can ignore this email."
        ),
        settings.DEFAULT_FROM_EMAIL,
        [user.email],
        fail_silently=True,
    )
    user.email_verification_sent_at = timezone.now()
    user.save(update_fields=["email_verification_sent_at"])
    log_event(request, "email_verification_sent", user=user)
    return True


class VerifyEmailView(APIView):
    """Called from the frontend after the user clicks the link in their email."""
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        uidb64 = str(request.data.get("uid", "")).strip()
        token = str(request.data.get("token", "")).strip()
        if not uidb64 or not token:
            return Response({"detail": "This verification link is invalid."}, status=status.HTTP_400_BAD_REQUEST)

        try:
            uid = force_str(urlsafe_base64_decode(uidb64))
            user = User.objects.get(pk=uid)
        except (User.DoesNotExist, ValueError, TypeError, OverflowError):
            user = None

        if user is None or not default_token_generator.check_token(user, token):
            log_event(request, "email_verification_failed", username_attempted="")
            return Response(
                {"detail": "This verification link is invalid or has expired."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if user.email_verified:
            return Response({"detail": "This email is already verified."})

        user.email_verified = True
        user.save(update_fields=["email_verified"])
        log_event(request, "email_verified", user=user)
        return Response({"detail": "Email verified. You can now sign in."})


class ResendVerificationView(APIView):
    """Re-sends the verification email. Rate-limited and requires a fresh login
    (so we know who to send it to)."""
    permission_classes = [IsAuthenticated]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "login"

    def post(self, request):
        user = request.user
        if user.email_verified:
            return Response({"detail": "Your email is already verified."})
        if user.email_verification_sent_at:
            elapsed = timezone.now() - user.email_verification_sent_at
            if elapsed < timedelta(seconds=VERIFICATION_RESEND_SECONDS):
                wait = VERIFICATION_RESEND_SECONDS - int(elapsed.total_seconds())
                return Response(
                    {"detail": f"Please wait {wait}s before requesting another email."},
                    status=status.HTTP_429_TOO_MANY_REQUESTS,
                )
        send_verification_email(request, user)
        return Response({"detail": "Verification email sent."})