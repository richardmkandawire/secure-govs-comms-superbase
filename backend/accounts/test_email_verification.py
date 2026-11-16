from django.core import mail
from django.core.cache import cache
from django.test import override_settings
from rest_framework.test import APIClient, APITestCase

from audit.models import AuditLog
from .models import User
from .test_registration import PAYLOAD, PW


@override_settings(MFA_ENFORCED=False)  # focus on email verification, not MFA
class EmailVerificationTests(APITestCase):
    def setUp(self):
        cache.clear()
        mail.outbox.clear()

    def register(self):
        return APIClient().post("/api/auth/register/", PAYLOAD, format="json")

    def extract_link(self):
        self.assertEqual(len(mail.outbox), 1, "expected one verification email")
        body = mail.outbox[0].body
        for line in body.splitlines():
            if "/verify-email?" in line:
                return line.strip()
        self.fail("verification link not found")

    def confirm(self, link):
        from urllib.parse import urlparse, parse_qs
        q = parse_qs(urlparse(link).query)
        return APIClient().post(
            "/api/auth/verify-email/",
            {"uid": q["uid"][0], "token": q["token"][0]},
            format="json",
        )

    def test_registration_sends_email_and_blocks_login(self):
        self.assertEqual(self.register().status_code, 201)
        self.assertEqual(len(mail.outbox), 1)
        user = User.objects.get(username="newstaff")
        self.assertFalse(user.email_verified)
        self.assertEqual(user.approval_status, "pending")

        # Approve so only email verification stands in the way
        user.approval_status, user.is_active, user.role = "approved", True, "staff"
        user.save()

        r = APIClient().post("/api/auth/login/", {"username": "newstaff", "password": PW}, format="json")
        self.assertEqual(r.status_code, 403)
        self.assertTrue(r.json().get("needs_email_verification"))
        self.assertTrue(AuditLog.objects.filter(action="login_blocked_unverified").exists())

    def test_full_flow_verifies_email(self):
        self.register()
        user = User.objects.get(username="newstaff")
        user.approval_status, user.is_active, user.role = "approved", True, "staff"
        user.save()

        link = self.extract_link()
        r = self.confirm(link)
        self.assertEqual(r.status_code, 200, r.content)
        user.refresh_from_db()
        self.assertTrue(user.email_verified)
        self.assertTrue(AuditLog.objects.filter(action="email_verified").exists())

        login = APIClient().post("/api/auth/login/", {"username": "newstaff", "password": PW}, format="json")
        self.assertEqual(login.status_code, 200)

    def test_bad_link_is_rejected(self):
        self.register()
        r = APIClient().post("/api/auth/verify-email/", {"uid": "x", "token": "y"}, format="json")
        self.assertEqual(r.status_code, 400)
        self.assertTrue(AuditLog.objects.filter(action="email_verification_failed").exists())

    def test_resend_rate_limited(self):
        self.register()
        user = User.objects.get(username="newstaff")
        c = APIClient()
        c.force_login(user)
        r1 = c.post("/api/auth/verify-email/resend/")
        self.assertEqual(r1.status_code, 200)
        r2 = c.post("/api/auth/verify-email/resend/")
        self.assertEqual(r2.status_code, 429)

    def test_already_verified_is_a_noop(self):
        self.register()
        user = User.objects.get(username="newstaff")
        user.email_verified = True
        user.save()
        link = self.extract_link()
        r = self.confirm(link)
        self.assertEqual(r.status_code, 200)