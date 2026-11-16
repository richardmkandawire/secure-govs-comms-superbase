import json

from django.conf import settings
from django.db import transaction
from django.utils import timezone
from django_otp.plugins.otp_static.models import StaticDevice
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from webauthn import (
    generate_authentication_options,
    generate_registration_options,
    options_to_json,
    verify_authentication_response,
    verify_registration_response,
)
from webauthn.helpers import base64url_to_bytes, bytes_to_base64url
from webauthn.helpers.structs import (
    AuthenticatorSelectionCriteria,
    PublicKeyCredentialDescriptor,
    UserVerificationRequirement,
)

from audit.utils import log_event
from .mfa import format_backup_code, generate_backup_codes, has_mfa_method, mark_user_verified
from .mfa_views import MfaBaseView, no_store
from .models import Passkey

CHALLENGE_KEY = "webauthn_challenge"
BAD_REQUEST = {"detail": "Passkey check failed. Please try again."}


def _descriptors(passkeys):
    return [PublicKeyCredentialDescriptor(id=base64url_to_bytes(p.credential_id)) for p in passkeys]


class PasskeyRegisterOptionsView(MfaBaseView):
    """Step 1 of adding a passkey. Allowed for a brand-new user (no second factor yet)
    or for a user who has already completed their second factor this session."""
    permission_classes = [IsAuthenticated]

    def post(self, request):
        user = request.user
        if has_mfa_method(user) and not user.is_verified():
            return Response(
                {"detail": "Complete your sign-in code first."}, status=status.HTTP_403_FORBIDDEN
            )
        options = generate_registration_options(
            rp_id=settings.WEBAUTHN_RP_ID,
            rp_name=settings.WEBAUTHN_RP_NAME,
            user_id=f"user-{user.pk}".encode(),
            user_name=user.username,
            user_display_name=user.get_full_name() or user.username,
            authenticator_selection=AuthenticatorSelectionCriteria(
                user_verification=UserVerificationRequirement.REQUIRED
            ),
            exclude_credentials=_descriptors(Passkey.objects.filter(user=user)),
        )
        request.session[CHALLENGE_KEY] = bytes_to_base64url(options.challenge)
        return no_store(Response(json.loads(options_to_json(options))))


class PasskeyRegisterVerifyView(MfaBaseView):
    """Step 2: verify the browser's response and store the public key."""
    permission_classes = [IsAuthenticated]

    def post(self, request):
        user = request.user
        if has_mfa_method(user) and not user.is_verified():
            return Response(
                {"detail": "Complete your sign-in code first."}, status=status.HTTP_403_FORBIDDEN
            )
        challenge = request.session.pop(CHALLENGE_KEY, None)
        if not challenge:
            return Response(BAD_REQUEST, status=status.HTTP_400_BAD_REQUEST)
        try:
            verified = verify_registration_response(
                credential=request.data,
                expected_challenge=base64url_to_bytes(challenge),
                expected_rp_id=settings.WEBAUTHN_RP_ID,
                expected_origin=settings.WEBAUTHN_ORIGINS,
                require_user_verification=True,
            )
        except Exception:  # any parsing/verification problem fails closed
            log_event(request, "passkey_register_failed", user=user)
            return Response(BAD_REQUEST, status=status.HTTP_400_BAD_REQUEST)

        transports = (request.data.get("response") or {}).get("transports") or []
        with transaction.atomic():
            passkey = Passkey.objects.create(
                user=user,
                name="Passkey",
                confirmed=True,
                credential_id=bytes_to_base64url(verified.credential_id),
                public_key=verified.credential_public_key,
                sign_count=verified.sign_count,
                transports=list(transports),
            )
            # Recovery path: make sure the user has backup codes
            codes = None
            if not StaticDevice.objects.filter(user=user).exists():
                codes = [format_backup_code(c) for c in generate_backup_codes(user)]

        request.session.cycle_key()
        mark_user_verified(request, user)
        log_event(request, "passkey_registered", user=user)
        return no_store(
            Response({"mfa": "verified", "backup_codes": codes}, status=status.HTTP_201_CREATED)
        )


class PasskeyLoginOptionsView(MfaBaseView):
    """Sign-in step 2 (option A): ask the device to verify the user."""
    permission_classes = [IsAuthenticated]

    def post(self, request):
        passkeys = list(Passkey.objects.filter(user=request.user, confirmed=True))
        if not passkeys:
            return Response(
                {"detail": "No passkey registered for this account."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        options = generate_authentication_options(
            rp_id=settings.WEBAUTHN_RP_ID,
            allow_credentials=_descriptors(passkeys),
            user_verification=UserVerificationRequirement.REQUIRED,
        )
        request.session[CHALLENGE_KEY] = bytes_to_base64url(options.challenge)
        return no_store(Response(json.loads(options_to_json(options))))


class PasskeyLoginVerifyView(MfaBaseView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        user = request.user
        challenge = request.session.pop(CHALLENGE_KEY, None)
        passkey = Passkey.objects.filter(
            user=user, confirmed=True, credential_id=str(request.data.get("id", ""))
        ).first()
        if not challenge or passkey is None:
            log_event(request, "passkey_failed", user=user)
            return Response(BAD_REQUEST, status=status.HTTP_400_BAD_REQUEST)
        try:
            verified = verify_authentication_response(
                credential=request.data,
                expected_challenge=base64url_to_bytes(challenge),
                expected_rp_id=settings.WEBAUTHN_RP_ID,
                expected_origin=settings.WEBAUTHN_ORIGINS,
                credential_public_key=bytes(passkey.public_key),
                credential_current_sign_count=passkey.sign_count,
                require_user_verification=True,
            )
        except Exception:
            log_event(request, "passkey_failed", user=user)
            return Response(BAD_REQUEST, status=status.HTTP_400_BAD_REQUEST)

        passkey.sign_count = verified.new_sign_count
        passkey.last_used_at = timezone.now()
        passkey.save(update_fields=["sign_count", "last_used_at"])
        request.session.cycle_key()
        mark_user_verified(request, user)
        log_event(request, "passkey_success", user=user)
        return Response({"mfa": "verified"})