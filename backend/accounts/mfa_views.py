import base64

from django.db import transaction
from django.shortcuts import get_object_or_404
from django.utils import timezone
from django_otp import login as otp_login
from django_otp import match_token
from django_otp.plugins.otp_static.models import StaticDevice
from django_otp.plugins.otp_totp.models import TOTPDevice
from rest_framework import serializers, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView

from audit.utils import log_event
from notifications.services import create_notification
from .mfa import (
    backup_codes_remaining,
    format_backup_code,
    generate_backup_codes,
    has_mfa_method,
    mfa_grace_deadline,
    mfa_methods,
    mfa_policy,
    mfa_required_for,
    mfa_state,
    normalize_token,
    terminate_sessions,
)
from .models import EmailOTPDevice, FaceTemplate, Passkey, SMSDevice, User
from .permissions import IsAdminRole, IsVerifiedUser

INVALID_CODE = {"detail": "Invalid or expired code."}


class TokenSerializer(serializers.Serializer):
    token = serializers.CharField(max_length=32)


class MfaBaseView(APIView):
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "mfa"


def no_store(response):
    response["Cache-Control"] = "no-store"
    return response


class MfaStatusView(APIView):
    """Lets the frontend know which screen to show after login or a page refresh."""
    permission_classes = [IsAuthenticated]

    def get(self, request):
        verified = request.user.is_verified()
        org = mfa_policy()
        deadline = mfa_grace_deadline(org)
        return Response(
            {
                "mfa": mfa_state(request.user, verified),
                "backup_codes_remaining": backup_codes_remaining(request.user),
                "enforced": mfa_required_for(request.user),
                "grace_until": deadline.isoformat() if deadline else None,
                "required_roles": list(org.mfa_required_roles or []) if org else [],
            }
        )


class TotpSetupView(MfaBaseView):
    """Step 1 of enrollment: create an unconfirmed device and return its secret."""
    permission_classes = [IsAuthenticated]

    def post(self, request):
        user = request.user
        if has_mfa_method(user) and not request.user.is_verified():
            return Response(
                {"detail": "Complete your sign-in code first."},
                status=status.HTTP_403_FORBIDDEN,
            )
        if TOTPDevice.objects.filter(user=user, confirmed=True).exists():
            return Response(
                {"detail": "Authenticator already set up. Ask an administrator to reset it."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        TOTPDevice.objects.filter(user=user, confirmed=False).delete()
        device = TOTPDevice.objects.create(user=user, name="authenticator", confirmed=False)
        log_event(request, "mfa_setup_started", user=user)
        return no_store(
            Response(
                {
                    "otpauth_url": device.config_url,  # frontend renders this as a QR code
                    "secret": base64.b32encode(device.bin_key).decode(),  # manual entry
                }
            )
        )


class TotpConfirmView(MfaBaseView):
    """Step 2 of enrollment: user proves the app works, then receives backup codes."""
    permission_classes = [IsAuthenticated]

    def post(self, request):
        s = TokenSerializer(data=request.data)
        s.is_valid(raise_exception=True)
        token = normalize_token(s.validated_data["token"])
        user = request.user

        if has_mfa_method(user) and not request.user.is_verified():
            return Response(
                {"detail": "Complete your sign-in code first."},
                status=status.HTTP_403_FORBIDDEN,
            )
        if TOTPDevice.objects.filter(user=user, confirmed=True).exists():
            return Response(
                {"detail": "Authenticator already set up."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        device = TOTPDevice.objects.filter(user=user, confirmed=False).order_by("-id").first()
        if device is None:
            return Response(
                {"detail": "Start the setup first."}, status=status.HTTP_400_BAD_REQUEST
            )

        if not token.isdigit() or not device.verify_token(token):
            log_event(request, "mfa_setup_failed", user=user)
            return Response(INVALID_CODE, status=status.HTTP_400_BAD_REQUEST)

        with transaction.atomic():
            device.confirmed = True
            device.save()
            codes = generate_backup_codes(user)

        request.session.cycle_key()
        otp_login(request, device)
        log_event(request, "mfa_enrolled", user=user)
        return no_store(
            Response(
                {
                    "mfa": "verified",
                    "backup_codes": [format_backup_code(c) for c in codes],
                    "detail": "Save these backup codes somewhere safe. They are shown only once.",
                },
                status=status.HTTP_201_CREATED,
            )
        )


class MfaVerifyView(MfaBaseView):
    """Login step 2: accepts a 6-digit authenticator code or a one-time backup code."""
    permission_classes = [IsAuthenticated]

    def post(self, request):
        s = TokenSerializer(data=request.data)
        s.is_valid(raise_exception=True)
        token = normalize_token(s.validated_data["token"])
        user = request.user

        if not has_mfa_method(user):
            return Response(
                {"detail": "Set up your authenticator first."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        device = match_token(user, token)
        if device is None:
            log_event(request, "mfa_failed", user=user)
            return Response(INVALID_CODE, status=status.HTTP_400_BAD_REQUEST)

        request.session.cycle_key()
        otp_login(request, device)

        remaining = backup_codes_remaining(user)
        if isinstance(device, StaticDevice):
            log_event(request, "mfa_backup_code_used", user=user, remaining=remaining)
        log_event(request, "mfa_success", user=user)
        return Response({"mfa": "verified", "backup_codes_remaining": remaining})


class BackupCodesRegenerateView(MfaBaseView):
    """Issues a fresh set of backup codes (old ones stop working).
    Requires a current authenticator code, not just a session."""
    permission_classes = [IsVerifiedUser]

    def post(self, request):
        s = TokenSerializer(data=request.data)
        s.is_valid(raise_exception=True)
        token = normalize_token(s.validated_data["token"])
        user = request.user

        device = TOTPDevice.objects.filter(user=user, confirmed=True).first()
        if device is None or not token.isdigit() or not device.verify_token(token):
            log_event(request, "mfa_backup_regen_failed", user=user)
            return Response(INVALID_CODE, status=status.HTTP_400_BAD_REQUEST)

        codes = generate_backup_codes(user)
        log_event(request, "mfa_backup_regenerated", user=user)
        return no_store(
            Response({"backup_codes": [format_backup_code(c) for c in codes]})
        )


class MfaRemoveView(MfaBaseView):
    """User removes one of their own second-step methods from Settings.

    Safety rules:
    - Must be fully verified this session (i.e. has completed a second factor).
    - Cannot remove the last remaining method (would lock the user out).
    - Only the 4 methods we know about are accepted.
    - Every removal is logged.
    """
    permission_classes = [IsVerifiedUser]

    ALLOWED = {"totp", "backup", "passkey", "face", "email", "sms"}

    def post(self, request):
        method = str(request.data.get("method", "")).strip().lower()
        if method not in self.ALLOWED:
            return Response({"detail": "Unknown method."}, status=status.HTTP_400_BAD_REQUEST)

        user = request.user
        methods = mfa_methods(user)
        if method not in methods:
            return Response({"detail": "That method is not enabled."}, status=status.HTTP_400_BAD_REQUEST)
        if len(methods) <= 1:
            return Response(
                {"detail": "You must keep at least one MFA method."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if method == "totp":
            TOTPDevice.objects.filter(user=user).delete()
        elif method == "backup":
            StaticDevice.objects.filter(user=user).delete()
        elif method == "passkey":
            Passkey.objects.filter(user=user).delete()
        elif method == "face":
            FaceTemplate.objects.filter(user=user).delete()
        elif method == "email":
            EmailOTPDevice.objects.filter(user=user).delete()
        elif method == "sms":
            SMSDevice.objects.filter(user=user).delete()

        remaining = mfa_methods(user)
        log_event(request, "mfa_method_removed", user=user, method=method)
        return Response({"methods": remaining})


class MfaResetView(APIView):
    """Recovery process: an administrator removes a user's authenticator and backup
    codes (e.g. lost phone, after verifying their identity). The user is logged out
    everywhere and must enroll again at next login."""
    permission_classes = [IsAdminRole]

    def post(self, request, user_id):
        target = get_object_or_404(User, pk=user_id)
        if target.pk == request.user.pk:
            return Response(
                {"detail": "Administrators cannot reset their own authenticator."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        with transaction.atomic():
            TOTPDevice.objects.filter(user=target).delete()
            StaticDevice.objects.filter(user=target).delete()
            Passkey.objects.filter(user=target).delete()
            FaceTemplate.objects.filter(user=target).delete()
            EmailOTPDevice.objects.filter(user=target).delete()
            SMSDevice.objects.filter(user=target).delete()

            # Notify the user that an admin reset their second step
            create_notification(
                user=target,
                kind="mfa_reset",
                payload={"by": request.user.username},
            )

        sessions_ended = terminate_sessions(target)
        log_event(
            request, "mfa_reset", user=request.user,
            target_user_id=target.pk, target_username=target.username,
            sessions_ended=sessions_ended,
        )
        return Response({"detail": f"Authenticator reset for {target.username}."})