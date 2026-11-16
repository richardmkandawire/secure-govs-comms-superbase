import json
import re
from unittest.mock import patch
from urllib.parse import parse_qs

from django.core.cache import cache
from django.test import override_settings
from django_otp import DEVICE_ID_SESSION_KEY
from rest_framework.test import APITestCase

from .models import EmailOTPDevice, SMSDevice, User

PASSWORD = "Str0ng-Passw0rd!x"


@override_settings(MFA_ENFORCED=True, EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend")
class SideChannelOTPTests(APITestCase):
    def setUp(self):
        cache.clear()
        self.user = User.objects.create_user(
            "factor-user", email="factor@example.org", password=PASSWORD, role="staff"
        )

        self.user.email_verified = True
        self.user.save(update_fields=["email_verified"])

    def password_login(self):
        return self.client.post(
            "/api/auth/login/",
            {"username": self.user.username, "password": PASSWORD},
            format="json",
        )

    @staticmethod
    def delivered_email_code(mock_send):
        message = mock_send.call_args.kwargs["message"]
        return re.search(r"\b(\d{6})\b", message).group(1)

    @patch("accounts.otp_views.send_mail", return_value=1)
    def test_email_enrollment_and_signin_use_hashed_expiring_device(self, send_mail):
        self.password_login()
        setup = self.client.post("/api/auth/mfa/email/setup/", {}, format="json")
        self.assertEqual(setup.status_code, 200)
        self.assertNotIn("otp", setup.data)
        device = EmailOTPDevice.objects.get(user=self.user)
        code = self.delivered_email_code(send_mail)
        self.assertNotEqual(device.key, code)
        self.assertTrue(device.verify_token(code))
        device.refresh_from_db()
        self.assertEqual(device.key, "")

        device.confirmed = True
        device.save(update_fields=["confirmed"])
        self.assertIn("email", self.password_login().data["methods"])

        challenge = self.client.post(
            "/api/auth/mfa/challenge/", {"method": "email"}, format="json"
        )
        self.assertEqual(challenge.status_code, 200)
        code = self.delivered_email_code(send_mail)
        verified = self.client.post(
            "/api/auth/mfa/verify/", {"token": code}, format="json"
        )
        self.assertEqual(verified.status_code, 200)
        self.assertIn(DEVICE_ID_SESSION_KEY, self.client.session)

    @override_settings(
        TWILIO_ACCOUNT_SID="ACtest",
        TWILIO_AUTH_TOKEN="test-token",
        TWILIO_FROM_NUMBER="+15550000000",
    )
    @patch("accounts.otp_views.urlopen")
    def test_sms_enrollment_and_signin_use_twilio_without_returning_the_code(
        self, urlopen,
    ):
        response = urlopen.return_value.__enter__.return_value
        response.status = 201
        response.read.return_value = json.dumps({"status": "queued"}).encode()
        self.password_login()

        setup = self.client.post(
            "/api/auth/mfa/sms/setup/",
            {"phone_number": "+15551234567"},
            format="json",
        )
        self.assertEqual(setup.status_code, 200)
        self.assertNotIn("otp", setup.data)
        setup_code = parse_qs(urlopen.call_args.args[0].data.decode())["Body"][0]
        code = re.search(r"\b(\d{6})\b", setup_code).group(1)
        self.assertTrue(SMSDevice.objects.get(user=self.user).verify_token(code))

        device = SMSDevice.objects.get(user=self.user)
        device.confirmed = True
        device.save(update_fields=["confirmed"])
        self.assertIn("sms", self.password_login().data["methods"])

        challenge = self.client.post(
            "/api/auth/mfa/challenge/", {"method": "sms"}, format="json"
        )
        self.assertEqual(challenge.status_code, 200)
        challenge_body = parse_qs(urlopen.call_args.args[0].data.decode())["Body"][0]
        code = re.search(r"\b(\d{6})\b", challenge_body).group(1)
        verified = self.client.post(
            "/api/auth/mfa/verify/", {"token": code}, format="json"
        )
        self.assertEqual(verified.status_code, 200)
        self.assertIn(DEVICE_ID_SESSION_KEY, self.client.session)

    @override_settings(
        TWILIO_ACCOUNT_SID="",
        TWILIO_AUTH_TOKEN="",
        TWILIO_FROM_NUMBER="",
    )
    def test_sms_setup_fails_closed_when_twilio_is_unconfigured(self):
        self.password_login()
        response = self.client.post(
            "/api/auth/mfa/sms/setup/",
            {"phone_number": "+15551234567"},
            format="json",
        )
        self.assertEqual(response.status_code, 503)
        self.assertFalse(SMSDevice.objects.filter(user=self.user).exists())
        self.assertNotIn("otp", response.data)
