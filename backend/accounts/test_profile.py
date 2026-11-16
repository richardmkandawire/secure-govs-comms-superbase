from io import BytesIO
import json
from tempfile import TemporaryDirectory

from django.core.cache import cache
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import override_settings
from PIL import Image
from rest_framework.test import APIClient, APITestCase

from audit.models import AuditLog
from .models import Department, User
from .test_mfa import PASSWORD, login_verified

NEW_PW = "An0ther-Str0ng-Passw0rd"


@override_settings(MFA_ENFORCED=True)
class ProfileTests(APITestCase):
    def setUp(self):
        cache.clear()
        department, _ = Department.objects.get_or_create(name="Health")
        mk = lambda name, role: User.objects.create_user(
            name, email=f"{name}@example.org", password=PASSWORD, role=role,
            first_name=name.title(), last_name="Test", department=department)
        self.staff, self.head, self.admin, self.citizen = (
            mk("sam", "staff"), mk("hana", "dept_head"), mk("boss", "admin"), mk("cora", "citizen"))
        User.objects.filter(
            pk__in=[u.pk for u in (self.staff, self.head, self.admin, self.citizen)]
        ).update(email_verified=True, approval_status=User.ApprovalStatus.APPROVED)
        self.c = {}
        for u in (self.staff, self.head, self.admin, self.citizen):
            self.c[u.username] = APIClient()
            login_verified(self.c[u.username], u)

    def patch(self, who, **body):
        return self.c[who].patch("/api/auth/profile/", body, format="json")

    # --- reading ------------------------------------------------------------------
    def test_profile_shows_role_based_editable_fields_and_security(self):
        got = self.c["sam"].get("/api/auth/profile/").json()
        self.assertEqual(got["editable_fields"], ["first_name", "last_name", "email"])
        self.assertEqual(got["role"], "staff")
        self.assertIn("totp", got["security"]["methods"])
        self.assertEqual(self.c["hana"].get("/api/auth/profile/").json()["editable_fields"][-1], "department")
        self.assertEqual(self.c["boss"].get("/api/auth/profile/").json()["editable_fields"][-1], "department")
        self.assertEqual(self.c["cora"].get("/api/auth/profile/").json()["editable_fields"], ["first_name", "last_name", "email"])

    def test_needs_a_fully_signed_in_user(self):
        self.assertEqual(APIClient().get("/api/auth/profile/").status_code, 401)
        password_only = APIClient()
        password_only.post("/api/auth/login/", {"username": "sam", "password": PASSWORD}, format="json")
        self.assertEqual(password_only.get("/api/auth/profile/").status_code, 403)
        self.assertEqual(password_only.patch("/api/auth/profile/", {"first_name": "X"}, format="json").status_code, 403)

    # --- editing ------------------------------------------------------------------
    def test_everyone_can_change_their_name(self):
        for who in ("sam", "hana", "boss", "cora"):
            self.assertEqual(self.patch(who, first_name="  Renamed ").status_code, 200)
            self.assertEqual(User.objects.get(username=who).first_name, "Renamed")

    def test_only_heads_and_admins_can_change_their_department(self):
        self.assertEqual(self.patch("sam", department="Finance").status_code, 400)
        self.assertEqual(User.objects.get(username="sam").department.name, "Health")
        self.assertEqual(self.patch("hana", department="Finance").status_code, 200)
        self.assertEqual(self.patch("boss", department="IT").status_code, 200)

    def test_nobody_can_change_role_or_privileges_through_the_profile(self):
        for field, value in (("role", "admin"), ("username", "root"), ("is_active", False), ("is_staff", True),
                             ("is_superuser", True), ("approval_status", "approved"), ("password", "x")):
            r = self.patch("sam", **{field: value})
            self.assertEqual(r.status_code, 400, field)
        u = User.objects.get(username="sam")
        self.assertEqual((u.role, u.username, u.is_active, u.is_staff, u.is_superuser), ("staff", "sam", True, False, False))

    def test_email_change_needs_current_password_and_a_free_valid_address(self):
        self.assertEqual(self.patch("sam", email="new@example.org").status_code, 400)
        self.assertEqual(self.patch("sam", email="new@example.org", current_password="wrong").status_code, 400)
        self.assertEqual(self.patch("sam", email="not-an-email", current_password=PASSWORD).status_code, 400)
        self.assertEqual(self.patch("sam", email="HANA@example.org", current_password=PASSWORD).status_code, 400)
        self.assertEqual(self.patch("sam", email="new@example.org", current_password=PASSWORD).status_code, 200)
        self.assertEqual(User.objects.get(username="sam").email, "new@example.org")
        self.assertEqual(self.patch("sam", email="NEW@example.org").status_code, 200)  # same address: no password needed

    def test_blank_names_are_refused(self):
        self.assertEqual(self.patch("sam", first_name="   ").status_code, 400)

    def test_admin_can_upload_and_remove_a_profile_picture(self):
        image_bytes = BytesIO()
        Image.new("RGB", (32, 32), color=(24, 80, 120)).save(image_bytes, format="PNG")

        with TemporaryDirectory() as media_root, override_settings(MEDIA_ROOT=media_root):
            upload = SimpleUploadedFile(
                "avatar.png", image_bytes.getvalue(), content_type="image/png"
            )
            response = self.c["boss"].patch(
                "/api/auth/profile/",
                {"profile_picture": upload},
                format="multipart",
            )
            self.assertEqual(response.status_code, 200)
            self.assertTrue(response.data["profile_picture"].endswith(".jpg"))

            admin = User.objects.get(username="boss")
            stored_name = admin.profile_picture.name
            self.assertTrue(admin.profile_picture.storage.exists(stored_name))

            removal = self.c["boss"].patch(
                "/api/auth/profile/",
                {"remove_profile_picture": "true"},
                format="multipart",
            )
            self.assertEqual(removal.status_code, 200)
            self.assertIsNone(removal.data["profile_picture"])
            self.assertFalse(admin.profile_picture.storage.exists(stored_name))

    def test_invalid_profile_picture_is_rejected(self):
        upload = SimpleUploadedFile(
            "not-an-image.png", b"not an image", content_type="image/png"
        )
        response = self.c["sam"].patch(
            "/api/auth/profile/",
            {"profile_picture": upload},
            format="multipart",
        )
        self.assertEqual(response.status_code, 400)

    def test_audit_records_field_names_but_not_values(self):
        self.patch("sam", last_name="Confidential-Surname")
        log = AuditLog.objects.get(action="profile_updated")
        details = log.detail if isinstance(log.detail, dict) else json.loads(log.detail)
        self.assertEqual(details["fields"], "['last_name']")
        self.assertNotIn("Confidential", str(log.detail))

    # --- password -------------------------------------------------------------------
    def change(self, who="sam", **over):
        body = {"current_password": PASSWORD, "new_password": NEW_PW, "new_password_confirm": NEW_PW, **over}
        return self.c[who].post("/api/auth/profile/password/", body, format="json")

    def test_password_change_rules(self):
        self.assertEqual(self.change(current_password="wrong").status_code, 400)
        self.assertEqual(self.change(new_password="short", new_password_confirm="short").status_code, 400)
        self.assertEqual(self.change(new_password_confirm="Different-Passw0rd!x").status_code, 400)
        self.assertEqual(self.change(new_password="sam@example.org1", new_password_confirm="sam@example.org1").status_code, 400)
        self.assertTrue(User.objects.get(username="sam").check_password(PASSWORD))

    def test_password_change_keeps_this_browser_and_signs_out_others(self):
        other = APIClient()
        login_verified(other, self.staff)
        self.assertEqual(other.get("/api/auth/profile/").status_code, 200)

        self.assertEqual(self.change().status_code, 200)
        self.assertEqual(self.c["sam"].get("/api/auth/profile/").status_code, 200)  # still signed in
        self.assertEqual(other.get("/api/auth/profile/").status_code, 401)         # signed out
        self.assertTrue(User.objects.get(username="sam").check_password(NEW_PW))
        old = APIClient().post("/api/auth/login/", {"username": "sam", "password": PASSWORD}, format="json")
        self.assertEqual(old.status_code, 401)
        new = APIClient().post("/api/auth/login/", {"username": "sam", "password": NEW_PW}, format="json")
        self.assertEqual(new.status_code, 200)

    def test_audit_never_contains_passwords(self):
        self.change()
        blob = " ".join(str(l.detail) + l.action for l in AuditLog.objects.all())
        self.assertNotIn(NEW_PW, blob)
        self.assertNotIn(PASSWORD, blob)
        self.assertTrue(AuditLog.objects.filter(action="password_changed").exists())

    def test_five_wrong_current_passwords_lock_the_check_for_a_while(self):
        for _ in range(5):
            self.assertEqual(self.change(current_password="wrong").status_code, 400)
        self.assertEqual(self.change().status_code, 429)  # even the right one is refused now
        self.assertEqual(self.patch("sam", email="x@example.org", current_password=PASSWORD).status_code, 429)
        self.assertTrue(User.objects.get(username="sam").check_password(PASSWORD))