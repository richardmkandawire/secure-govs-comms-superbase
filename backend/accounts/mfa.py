"""Helpers for multi-factor authentication (TOTP + backup codes)."""
from datetime import timedelta

from django.conf import settings
from django.contrib.sessions.models import Session
from django.utils import timezone
from django_otp import login as otp_login
from django_otp.plugins.otp_static.models import StaticDevice, StaticToken
from django_otp.plugins.otp_totp.models import TOTPDevice

from .models import (
    EmailOTPDevice,
    FaceTemplate,
    Organization,
    Passkey,
    SMSDevice,
    VerifiedFactorDevice,
)

BACKUP_DEVICE_NAME = "backup"
BACKUP_CODE_COUNT = 10


def normalize_token(raw):
    """Accepts '123 456', 'ABCD-EFGH' etc. Digits stay as-is, backup codes are lowercased."""
    t = (raw or "").strip().replace(" ", "").replace("-", "")
    return t if t.isdigit() else t.lower()


def generate_backup_codes(user):
    """Replaces any existing backup codes with a fresh set. Returns the plain codes
    (the only time they are ever visible)."""
    StaticDevice.objects.filter(user=user, name=BACKUP_DEVICE_NAME).delete()
    device = StaticDevice.objects.create(user=user, name=BACKUP_DEVICE_NAME, confirmed=True)
    codes = [StaticToken.random_token() for _ in range(BACKUP_CODE_COUNT)]
    StaticToken.objects.bulk_create([StaticToken(device=device, token=c) for c in codes])
    return codes


def format_backup_code(code):
    return f"{code[:4]}-{code[4:]}"


def backup_codes_remaining(user):
    device = StaticDevice.objects.filter(user=user, name=BACKUP_DEVICE_NAME).first()
    return device.token_set.count() if device else 0


def mfa_policy():
    """The organization holding the MFA policy (singleton-ish). Never raises."""
    try:
        return Organization.objects.first()
    except Exception:
        return None


def mfa_required_for(user):
    """True when MFA must be enforced for this user.

    The global ``settings.MFA_ENFORCED`` switch always forces enforcement;
    otherwise the organization policy decides based on the user's role.
    Never raises.
    """
    try:
        if getattr(settings, "MFA_ENFORCED", False):
            return True
        org = mfa_policy()
        if org is None or not org.mfa_enforced:
            return False
        return getattr(user, "role", None) in (org.mfa_required_roles or [])
    except Exception:
        return False


def mfa_grace_deadline(org):
    """When the grace period ends for ``org``, or None if it never started."""
    if org is None or not org.mfa_grace_started_at:
        return None
    try:
        return org.mfa_grace_started_at + timedelta(days=org.mfa_grace_days)
    except Exception:
        return None


def mfa_state(user, verified=False):
    """Return whether the user is verified, needs a check, or needs to enroll a factor."""
    if verified or not mfa_required_for(user):
        return "verified"
    return "verify_required" if mfa_methods(user) else "setup_required"


def has_mfa_method(user):
    return bool(mfa_methods(user))


def terminate_sessions(user):
    """Deletes every active session belonging to the user. Returns how many."""
    count = 0
    for session in Session.objects.filter(expire_date__gt=timezone.now()).iterator():
        if session.get_decoded().get("_auth_user_id") == str(user.pk):
            session.delete()
            count += 1
    return count


def mfa_methods(user):
    """Which second steps this user can use, so the frontend can offer them."""
    methods = []
    if FaceTemplate.objects.filter(user=user, confirmed=True).exists():
        methods.append("face")
    if Passkey.objects.filter(user=user, confirmed=True).exists():
        methods.append("passkey")
    if TOTPDevice.objects.filter(user=user, confirmed=True).exists():
        methods.append("totp")
    if backup_codes_remaining(user):
        methods.append("backup")
    if EmailOTPDevice.objects.filter(user=user, confirmed=True).exists():
        methods.append("email")
    if SMSDevice.objects.filter(user=user, confirmed=True).exists():
        methods.append("sms")
    return methods


def mark_user_verified(request, user):
    """Persist a verified face/passkey result without treating it as an enrolled OTP factor."""
    device, _ = VerifiedFactorDevice.objects.get_or_create(
        user=user,
        name="verified-factor",
        defaults={"confirmed": False},
    )
    if device.confirmed:
        device.confirmed = False
        device.save(update_fields=["confirmed"])
    otp_login(request, device)