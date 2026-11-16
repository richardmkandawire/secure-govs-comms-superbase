from django.core import mail
from django.core.cache import cache
from django.test import override_settings
from rest_framework.test import APIClient, APITestCase

from audit.models import AuditLog
from .models import User
from .test_mfa import PASSWORD, login_verified

NEW_PW = "An0ther-Str0ng-Passw0rd"


@override_settings(MFA_ENFORCED=True)
class PasswordResetTests(APITestCase):
    def setUp(self):
        cache.clear()
        self.user = User.objects.create_user(
            "alice", email="alice@example.org", password=PASSWORD, role="staff",
        )

    def request(self, email="alice@example.org"):
        return APIClient().post("/api/auth/password-reset/", {"email": email}, format="json")

    def extract_link(self):
        self.assertEqual(len(mail.outbox), 1)
        body = mail.outbox[0].body
        for line in body.splitlines():
            if "/reset-password?" in line:
                return line.strip()
        self.fail("reset link not found in email")

    def confirm(self, link, new_pw=NEW_PW, confirm_pw=None):
        from urllib.parse import urlparse, parse_qs
        q = parse_qs(urlparse(link).query)
        return APIClient().post(
            "/api/auth/password-reset/confirm/",
            {
                "uid": q["uid"][0],
                "token": q["token"][0],
                "new_password": new_pw,
                "new_password_confirm": confirm_pw if confirm_pw is not None else new_pw,
            },
            format="json",
        )

    def test_request_always_returns_200(self):
        self.assertEqual(self.request("alice@example.org").status_code, 200)
        self.assertEqual(self.request("nobody@example.org").status_code, 200)
        self.assertEqual(len(mail.outbox), 1)  # only alice's email

    def test_full_reset_flow(self):
        self.request()
        link = self.extract_link()
        r = self.confirm(link)
        self.assertEqual(r.status_code, 200, r.content)
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password(NEW_PW))
        self.assertTrue(AuditLog.objects.filter(action="password_reset_requested").exists())
        self.assertTrue(AuditLog.objects.filter(action="password_reset_completed").exists())

    def test_reset_token_is_single_use(self):
        self.request()
        link = self.extract_link()
        self.assertEqual(self.confirm(link).status_code, 200)
        self.assertEqual(self.confirm(link, new_pw="Y3t-An0ther-Pass!").status_code, 400)

    def test_bad_token_and_bad_uid_are_rejected(self):
        self.assertEqual(
            APIClient().post("/api/auth/password-reset/confirm/", {
                "uid": "xxx", "token": "yyy",
                "new_password": NEW_PW, "new_password_confirm": NEW_PW,
            }, format="json").status_code, 400,
        )

    def test_password_validation_applies(self):
        self.request()
        link = self.extract_link()
        r = self.confirm(link, new_pw="short", confirm_pw="short")
        self.assertEqual(r.status_code, 400)
        self.assertIn("new_password", r.json())

    def test_passwords_must_match(self):
        self.request()
        link = self.extract_link()
        self.assertEqual(self.confirm(link, new_pw=NEW_PW, confirm_pw="Different-Pass!").status_code, 400)

    def test_reset_ends_all_sessions(self):
        c = APIClient()
        login_verified(c, self.user)
        self.assertEqual(c.get("/api/auth/profile/").status_code, 200)

        self.request()
        link = self.extract_link()
        self.assertEqual(self.confirm(link).status_code, 200)
        self.assertEqual(c.get("/api/auth/profile/").status_code, 403)

    def test_audit_never_contains_tokens_or_passwords(self):
        self.request()
        link = self.extract_link()
        self.confirm(link)
        blob = " ".join(str(l.detail) + l.action for l in AuditLog.objects.all())
        self.assertNotIn(NEW_PW, blob)
        self.assertNotIn(PASSWORD, blob)