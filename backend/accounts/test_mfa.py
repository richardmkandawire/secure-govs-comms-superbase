import time

from django.core.cache import cache
from django.test import override_settings
from django_otp import DEVICE_ID_SESSION_KEY
from django_otp.oath import TOTP
from django_otp.plugins.otp_static.models import StaticDevice
from django_otp.plugins.otp_totp.models import TOTPDevice
from rest_framework.test import APIClient, APITestCase

from audit.models import AuditLog
from .mfa import generate_backup_codes
from .models import User

PASSWORD = "Str0ng-Passw0rd!x"


def totp_token(device, offset_steps=0):
    """Current valid code for a device (offset_steps=1 gives the next 30s window)."""
    t = TOTP(device.bin_key, device.step, device.t0, device.digits, device.drift)
    t.time = time.time() + offset_steps * device.step
    return f"{t.token():0{device.digits}d}"


def make_device(user):
    return TOTPDevice.objects.create(user=user, name="authenticator", confirmed=True)


def login_verified(client, user):
    """Test helper for OTHER test modules too: a fully verified session."""
    device = TOTPDevice.objects.filter(user=user, confirmed=True).first() or make_device(user)
    client.force_login(user, backend="django.contrib.auth.backends.ModelBackend")
    session = client.session
    session[DEVICE_ID_SESSION_KEY] = device.persistent_id
    session.save()
    return device


@override_settings(MFA_ENFORCED=True)  # tests must not depend on the .env switch
class MfaTests(APITestCase):
    def setUp(self):
        cache.clear()  # reset throttle counters
        self.alice = User.objects.create_user("alice", password=PASSWORD, role="staff")
        self.bob = User.objects.create_user("bob", password=PASSWORD, role="staff")
        self.admin = User.objects.create_user("boss", password=PASSWORD, role="admin")

        User.objects.filter(pk__in=[self.alice.pk, self.bob.pk, self.admin.pk]).update(
            email_verified=True,
            approval_status=User.ApprovalStatus.APPROVED,
        )

    def password_login(self, client, username="alice"):
        return client.post("/api/auth/login/", {"username": username, "password": PASSWORD}, format="json")

    def post_token(self, client, path, token):
        return client.post(path, {"token": token}, format="json")

    # --- enrollment -------------------------------------------------------
    def test_password_only_session_cannot_use_the_api(self):
        r = self.password_login(self.client)
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.data["mfa"], "setup_required")
        self.assertEqual(self.client.get("/api/auth/users/").status_code, 403)

    def test_full_enrollment_flow(self):
        self.password_login(self.client)
        setup = self.client.post("/api/auth/mfa/totp/setup/")
        self.assertEqual(setup.status_code, 200)
        self.assertTrue(setup.data["otpauth_url"].startswith("otpauth://totp/"))
        self.assertIn("Secure", setup.data["otpauth_url"])
        self.assertTrue(setup.data["secret"])
        self.assertEqual(setup["Cache-Control"], "no-store")

        device = TOTPDevice.objects.get(user=self.alice)
        confirm = self.post_token(self.client, "/api/auth/mfa/totp/confirm/", totp_token(device))
        self.assertEqual(confirm.status_code, 201)
        self.assertEqual(len(confirm.data["backup_codes"]), 10)

        self.assertEqual(self.client.get("/api/auth/users/").status_code, 200)
        self.assertEqual(self.client.get("/api/auth/me/").data["mfa"], "verified")
        self.assertTrue(AuditLog.objects.filter(action="mfa_enrolled", user=self.alice).exists())

    def test_wrong_code_does_not_complete_enrollment(self):
        self.password_login(self.client)
        self.client.post("/api/auth/mfa/totp/setup/")
        r = self.post_token(self.client, "/api/auth/mfa/totp/confirm/", "000000")
        self.assertEqual(r.status_code, 400)
        self.assertFalse(TOTPDevice.objects.get(user=self.alice).confirmed)
        self.assertEqual(self.client.get("/api/auth/users/").status_code, 403)

    def test_password_only_session_cannot_replace_an_existing_second_factor(self):
        make_device(self.alice)
        self.password_login(self.client)
        self.assertEqual(self.client.post("/api/auth/mfa/totp/setup/").status_code, 403)

    def test_verified_user_cannot_set_up_twice(self):
        login_verified(self.client, self.alice)
        self.assertEqual(self.client.post("/api/auth/mfa/totp/setup/").status_code, 400)

    # --- login verification ----------------------------------------------
    def test_login_then_verify_with_authenticator_code(self):
        device = make_device(self.alice)
        r = self.password_login(self.client)
        self.assertEqual(r.data["mfa"], "verify_required")
        self.assertEqual(self.client.get("/api/auth/users/").status_code, 403)

        v = self.post_token(self.client, "/api/auth/mfa/verify/", totp_token(device))
        self.assertEqual(v.status_code, 200)
        self.assertEqual(v.data["mfa"], "verified")
        self.assertEqual(self.client.get("/api/auth/users/").status_code, 200)

    def test_bad_code_rejected_and_logged(self):
        make_device(self.alice)
        self.password_login(self.client)
        v = self.post_token(self.client, "/api/auth/mfa/verify/", "123456")
        self.assertEqual(v.status_code, 400)
        self.assertEqual(self.client.get("/api/auth/users/").status_code, 403)
        self.assertTrue(AuditLog.objects.filter(action="mfa_failed", user=self.alice).exists())

    def test_totp_code_cannot_be_replayed(self):
        device = make_device(self.alice)
        token = totp_token(device)
        self.password_login(self.client)
        self.assertEqual(self.post_token(self.client, "/api/auth/mfa/verify/", token).status_code, 200)

        other = APIClient()
        self.password_login(other)
        self.assertEqual(self.post_token(other, "/api/auth/mfa/verify/", token).status_code, 400)

    def test_backup_code_works_once_only(self):
        make_device(self.alice)
        code = generate_backup_codes(self.alice)[0]
        pretty = f"{code[:4]}-{code[4:]}".upper()  # users may type it with a dash and caps

        self.password_login(self.client)
        v = self.post_token(self.client, "/api/auth/mfa/verify/", pretty)
        self.assertEqual(v.status_code, 200)
        self.assertEqual(v.data["backup_codes_remaining"], 9)
        self.assertTrue(AuditLog.objects.filter(action="mfa_backup_code_used").exists())

        other = APIClient()
        self.password_login(other)
        self.assertEqual(self.post_token(other, "/api/auth/mfa/verify/", pretty).status_code, 400)

    def test_new_password_login_requires_second_factor_again(self):
        device = make_device(self.alice)
        self.password_login(self.client)
        self.post_token(self.client, "/api/auth/mfa/verify/", totp_token(device))
        self.assertEqual(self.client.get("/api/auth/users/").status_code, 200)
        r = self.password_login(self.client)  # same browser logs in again
        self.assertEqual(r.data["mfa"], "verify_required")
        self.assertEqual(self.client.get("/api/auth/users/").status_code, 403)

    # --- backup code regeneration ----------------------------------------
    def test_regenerating_backup_codes_needs_current_code(self):
        device = login_verified(self.client, self.alice)
        generate_backup_codes(self.alice)
        bad = self.post_token(self.client, "/api/auth/mfa/backup-codes/regenerate/", "000000")
        self.assertEqual(bad.status_code, 400)
        time.sleep(2.1)  # django-otp deliberately delays the next attempt after a wrong code
        good = self.post_token(self.client, "/api/auth/mfa/backup-codes/regenerate/", totp_token(device))
        self.assertEqual(good.status_code, 200)
        self.assertEqual(len(good.data["backup_codes"]), 10)

    # --- admin recovery ---------------------------------------------------
    def test_admin_can_reset_a_users_mfa_and_ends_their_sessions(self):
        login_verified(self.client, self.alice)  # alice has an active, verified session
        self.assertEqual(self.client.get("/api/auth/users/").status_code, 200)

        admin_client = APIClient()
        login_verified(admin_client, self.admin)
        r = admin_client.post(f"/api/auth/mfa/reset/{self.alice.pk}/")
        self.assertEqual(r.status_code, 200)

        self.assertFalse(TOTPDevice.objects.filter(user=self.alice).exists())
        self.assertFalse(StaticDevice.objects.filter(user=self.alice).exists())
        self.assertEqual(self.client.get("/api/auth/users/").status_code, 401)  # session gone
        log = AuditLog.objects.get(action="mfa_reset")
        self.assertEqual(log.user, self.admin)
        self.assertEqual(log.detail["target_username"], "alice")

        again = self.password_login(APIClient())
        self.assertEqual(again.data["mfa"], "setup_required")

    def test_staff_cannot_reset_mfa(self):
        login_verified(self.client, self.alice)
        r = self.client.post(f"/api/auth/mfa/reset/{self.bob.pk}/")
        self.assertEqual(r.status_code, 403)

    def test_admin_cannot_reset_own_mfa(self):
        login_verified(self.client, self.admin)
        r = self.client.post(f"/api/auth/mfa/reset/{self.admin.pk}/")
        self.assertEqual(r.status_code, 400)

    def test_admin_without_mfa_is_blocked_from_admin_only_endpoints(self):
        self.password_login(self.client, "boss")  # password only
        r = self.client.post(f"/api/auth/mfa/reset/{self.alice.pk}/")
        self.assertEqual(r.status_code, 403)

    # --- audit hygiene ----------------------------------------------------
    def test_audit_logs_never_contain_codes_or_secrets(self):
        self.password_login(self.client)
        setup = self.client.post("/api/auth/mfa/totp/setup/")
        device = TOTPDevice.objects.get(user=self.alice)
        token = totp_token(device)
        confirm = self.post_token(self.client, "/api/auth/mfa/totp/confirm/", token)
        blob = " ".join(str(l.detail) + l.action for l in AuditLog.objects.all())
        self.assertNotIn(setup.data["secret"], blob)
        self.assertNotIn(token, blob)
        for code in confirm.data["backup_codes"]:
            self.assertNotIn(code.replace("-", ""), blob)