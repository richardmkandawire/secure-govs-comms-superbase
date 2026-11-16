import base64
import json
import logging
import re
import secrets
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from django.conf import settings
from django.contrib.auth.hashers import make_password
from django.core.mail import send_mail
from django.utils import timezone
from django_otp import login as otp_login
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView

from audit.utils import log_event
from .mfa import has_mfa_method
from .models import EmailOTPDevice, SMSDevice

logger = logging.getLogger(__name__)
OTP_EXPIRY_SECONDS = 600
PHONE_PATTERN = re.compile(r"^\+[1-9]\d{7,14}$")


class OTPDeliveryError(Exception):
    pass


def generate_otp():
    return f"{secrets.randbelow(900000) + 100000:06d}"


def masked_email(email):
    local, domain = email.split("@", 1)
    return f"{local[:1]}***@{domain}"


def masked_phone(phone):
    return f"{phone[:3]}***{phone[-4:]}"


def _send_email_code(email, code):
    try:
        sent = send_mail(
            subject="Your SecureComms Verification Code",
            message=f"Your verification code is: {code}\n\nThis code expires in 10 minutes.",
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[email],
            fail_silently=False,
        )
    except Exception as exc:
        logger.warning("Email OTP delivery failed.")
        raise OTPDeliveryError("Email delivery failed.") from exc
    if sent != 1:
        raise OTPDeliveryError("Email delivery failed.")


def _send_sms_code(phone_number, code):
    sid = getattr(settings, "TWILIO_ACCOUNT_SID", "")
    token = getattr(settings, "TWILIO_AUTH_TOKEN", "")
    sender = getattr(settings, "TWILIO_FROM_NUMBER", "")
    if not sid or not token or not sender:
        raise OTPDeliveryError("SMS verification is not configured.")

    url = f"https://api.twilio.com/2010-04-01/Accounts/{sid}/Messages.json"
    body = urlencode(
        {
            "From": sender,
            "To": phone_number,
            "Body": f"Your SecureComms verification code is {code}. It expires in 10 minutes.",
        }
    ).encode()
    credentials = base64.b64encode(f"{sid}:{token}".encode()).decode()
    request = Request(
        url,
        data=body,
        headers={
            "Authorization": f"Basic {credentials}",
            "Content-Type": "application/x-www-form-urlencoded",
        },
        method="POST",
    )
    try:
        with urlopen(request, timeout=10) as response:
            if response.status not in (200, 201):
                raise OTPDeliveryError("SMS delivery failed.")
            result = json.loads(response.read())
    except (HTTPError, URLError, TimeoutError, json.JSONDecodeError) as exc:
        logger.warning("Twilio SMS delivery failed.")
        raise OTPDeliveryError("SMS delivery failed.") from exc
    if result.get("status") in {"failed", "undelivered"}:
        raise OTPDeliveryError("SMS delivery failed.")


def _save_code(device, code):
    device.key = make_password(code)
    device.created_at = timezone.now()
    device.save(update_fields=["key", "created_at"])


class OTPBaseView(APIView):
    permission_classes = [IsAuthenticated]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "mfa"

    def can_manage_devices(self, request):
        return not has_mfa_method(request.user) or request.user.is_verified()


class EmailOTPSetupView(OTPBaseView):
    """Enroll an email factor bound to the account's existing email address."""

    def post(self, request):
        user = request.user
        if not self.can_manage_devices(request):
            return Response(
                {"detail": "Complete your sign-in code first."},
                status=status.HTTP_403_FORBIDDEN,
            )
        if not user.email:
            return Response(
                {"detail": "Add an email address to your account before setting up email verification."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        if EmailOTPDevice.objects.filter(user=user, confirmed=True).exists():
            return Response(
                {"detail": "Email verification is already set up."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        EmailOTPDevice.objects.filter(user=user, confirmed=False).delete()
        code = generate_otp()
        device = EmailOTPDevice.objects.create(
            user=user,
            email=user.email,
            key=make_password(code),
        )
        try:
            _send_email_code(device.email, code)
        except OTPDeliveryError:
            device.delete()
            return Response(
                {"detail": "Could not send the verification code. Check email configuration and try again."},
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )
        log_event(request, "mfa_email_challenge_sent", user=user)
        return Response(
            {"detail": "Verification code sent.", "email_masked": masked_email(device.email)}
        )


class EmailOTPVerifyView(OTPBaseView):
    """Confirm an email factor and establish a verified OTP session."""

    def post(self, request):
        code = str(request.data.get("otp", ""))
        device = EmailOTPDevice.objects.filter(
            user=request.user, confirmed=False
        ).first()
        if device is None or not device.verify_token(code):
            return Response(
                {"detail": "Invalid or expired verification code."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        device.confirmed = True
        device.save(update_fields=["confirmed"])
        request.session.cycle_key()
        otp_login(request, device)
        log_event(request, "mfa_email_enrolled", user=request.user)
        return Response({"detail": "Email verification enabled.", "method": "email"})


class SMSOTPSetupView(OTPBaseView):
    """Enroll a Twilio-delivered SMS factor."""

    def post(self, request):
        user = request.user
        if not self.can_manage_devices(request):
            return Response(
                {"detail": "Complete your sign-in code first."},
                status=status.HTTP_403_FORBIDDEN,
            )
        phone_number = str(request.data.get("phone_number", "")).strip()
        if not PHONE_PATTERN.fullmatch(phone_number):
            return Response(
                {"phone_number": ["Enter a valid phone number in international format, such as +15551234567."]},
                status=status.HTTP_400_BAD_REQUEST,
            )
        if SMSDevice.objects.filter(user=user, confirmed=True).exists():
            return Response(
                {"detail": "SMS verification is already set up."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        SMSDevice.objects.filter(user=user, confirmed=False).delete()
        code = generate_otp()
        device = SMSDevice.objects.create(
            user=user,
            phone_number=phone_number,
            key=make_password(code),
        )
        try:
            _send_sms_code(phone_number, code)
        except OTPDeliveryError:
            device.delete()
            return Response(
                {"detail": "Could not send the verification code. Check Twilio configuration and try again."},
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )
        log_event(request, "mfa_sms_challenge_sent", user=user)
        return Response(
            {"detail": "Verification code sent.", "phone_masked": masked_phone(phone_number)}
        )


class SMSOTPVerifyView(OTPBaseView):
    """Confirm an SMS factor and establish a verified OTP session."""

    def post(self, request):
        code = str(request.data.get("otp", ""))
        device = SMSDevice.objects.filter(user=request.user, confirmed=False).first()
        if device is None or not device.verify_token(code):
            return Response(
                {"detail": "Invalid or expired verification code."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        device.confirmed = True
        device.save(update_fields=["confirmed"])
        request.session.cycle_key()
        otp_login(request, device)
        log_event(request, "mfa_sms_enrolled", user=request.user)
        return Response({"detail": "SMS verification enabled.", "method": "sms"})


class OTPChallengeView(OTPBaseView):
    """Send a fresh one-time code to an already enrolled factor during sign-in."""

    def post(self, request):
        method = str(request.data.get("method", "")).strip().lower()
        if method == "email":
            device = EmailOTPDevice.objects.filter(
                user=request.user, confirmed=True
            ).first()
            if device is None:
                return Response({"detail": "Email verification is not set up."}, status=400)
            code = generate_otp()
            _save_code(device, code)
            try:
                _send_email_code(device.email, code)
            except OTPDeliveryError:
                return Response(
                    {"detail": "Could not send the verification code. Try again later."},
                    status=status.HTTP_503_SERVICE_UNAVAILABLE,
                )
            log_event(request, "mfa_email_challenge_sent", user=request.user)
            return Response({"detail": "Verification code sent.", "destination": masked_email(device.email)})

        if method == "sms":
            device = SMSDevice.objects.filter(
                user=request.user, confirmed=True
            ).first()
            if device is None:
                return Response({"detail": "SMS verification is not set up."}, status=400)
            code = generate_otp()
            _save_code(device, code)
            try:
                _send_sms_code(device.phone_number, code)
            except OTPDeliveryError:
                return Response(
                    {"detail": "Could not send the verification code. Try again later."},
                    status=status.HTTP_503_SERVICE_UNAVAILABLE,
                )
            log_event(request, "mfa_sms_challenge_sent", user=request.user)
            return Response({"detail": "Verification code sent.", "destination": masked_phone(device.phone_number)})

        return Response(
            {"detail": "Choose a configured email or SMS method."},
            status=status.HTTP_400_BAD_REQUEST,
        )
