from django.core.cache import cache
from django.test import override_settings
from rest_framework.test import APIClient, APITestCase

from audit.models import AuditLog
from .models import User
from .test_mfa import PASSWORD, login_verified, make_device

PAYLOAD = {"username": "newhire", "first_name": "Ngozi", "last_name": "Phiri", "email": "n@example.org",
           "department": "Health", "password": PASSWORD, "password_confirm": PASSWORD, "consent": True}


@override_settings(MFA_ENFORCED=True)
class AdminApiTests(APITestCase):
    def setUp(self):
        cache.clear()
        self.admin = User.objects.create_user("boss", password=PASSWORD, role="admin")
        self.staff = User.objects.create_user("sam", password=PASSWORD, role="staff")
        self.ac, self.sc = APIClient(), APIClient()
        login_verified(self.ac, self.admin)
        login_verified(self.sc, self.staff)

    def register(self):
        APIClient().post("/api/auth/register/", PAYLOAD, format="json")
        return User.objects.get(username="newhire")

    def test_only_verified_admins_can_use_the_admin_api(self):
        paths = ["summary/", "users/", "audit/"]
        for p in paths:
            self.assertEqual(self.sc.get(f"/api/admin/{p}").status_code, 403)
            self.assertEqual(APIClient().get(f"/api/admin/{p}").status_code, 403)
        password_only = APIClient()
        password_only.post("/api/auth/login/", {"username": "boss", "password": PASSWORD}, format="json")
        self.assertEqual(password_only.get("/api/admin/summary/").status_code, 403)
        pk = self.staff.pk
        self.assertEqual(self.sc.patch(f"/api/admin/users/{pk}/", {"role": "admin"}, format="json").status_code, 403)
        self.assertEqual(self.sc.post(f"/api/admin/users/{pk}/approve/", {"role": "admin"}, format="json").status_code, 403)

    def test_summary_counts(self):
        self.register()
        User.objects.create_user("nodevice", password=PASSWORD, role="staff")  # no second step yet
        r = self.ac.get("/api/admin/summary/").json()
        self.assertEqual(r["pending_registrations"], 1)  # the new registration is not "active"
        self.assertEqual(r["active_users"], 3)
        self.assertEqual(r["without_second_step"], 1)  # boss and sam both have a device
        self.assertEqual(r["by_role"]["staff"], 2)

    def test_approve_assigns_role_and_user_can_then_sign_in(self):
        new = self.register()
        r = self.ac.post(f"/api/admin/users/{new.pk}/approve/", {"role": "staff"}, format="json")
        self.assertEqual(r.status_code, 200)
        new.refresh_from_db()
        self.assertEqual((new.role, new.is_active, new.approval_status), ("staff", True, "approved"))
        login = APIClient().post("/api/auth/login/", {"username": "newhire", "password": PASSWORD}, format="json")
        self.assertEqual(login.status_code, 200)
        log = AuditLog.objects.get(action="registration_approved")
        self.assertEqual((log.user, log.detail["role"]), (self.admin, "staff"))

    def test_approve_needs_a_valid_role_and_only_works_once(self):
        new = self.register()
        for bad in ({}, {"role": "root"}, {"role": ""}):
            self.assertEqual(self.ac.post(f"/api/admin/users/{new.pk}/approve/", bad, format="json").status_code, 400)
        self.assertEqual(self.ac.post(f"/api/admin/users/{new.pk}/approve/", {"role": "staff"}, format="json").status_code, 200)
        self.assertEqual(self.ac.post(f"/api/admin/users/{new.pk}/approve/", {"role": "admin"}, format="json").status_code, 400)

    def test_reject(self):
        new = self.register()
        self.assertEqual(self.ac.post(f"/api/admin/users/{new.pk}/reject/").status_code, 200)
        new.refresh_from_db()
        self.assertEqual((new.approval_status, new.is_active), ("rejected", False))
        self.assertEqual(self.ac.post(f"/api/admin/users/{self.staff.pk}/reject/").status_code, 400)  # not pending

    def test_user_list_filters_and_never_exposes_passwords(self):
        self.register()
        pending = self.ac.get("/api/admin/users/?status=pending").json()
        self.assertEqual([u["username"] for u in pending], ["newhire"])
        found = self.ac.get("/api/admin/users/?q=SA").json()
        self.assertEqual([u["username"] for u in found], ["sam"])
        self.assertNotIn("password", str(self.ac.get("/api/admin/users/").content).lower())

    def test_change_role_and_deactivate_ends_sessions(self):
        pk = self.staff.pk
        self.assertEqual(self.ac.patch(f"/api/admin/users/{pk}/", {"role": "dept_head"}, format="json").status_code, 200)
        self.staff.refresh_from_db()
        self.assertEqual(self.staff.role, "dept_head")
        self.assertEqual(self.sc.get("/api/auth/users/").status_code, 200)

        self.assertEqual(self.ac.patch(f"/api/admin/users/{pk}/", {"is_active": False}, format="json").status_code, 200)
        self.assertEqual(self.sc.get("/api/auth/users/").status_code, 403)  # session ended
        login = APIClient().post("/api/auth/login/", {"username": "sam", "password": PASSWORD}, format="json")
        self.assertEqual(login.status_code, 401)

    def test_admin_cannot_change_own_account_or_send_bad_values(self):
        me = self.admin.pk
        self.assertEqual(self.ac.patch(f"/api/admin/users/{me}/", {"role": "staff"}, format="json").status_code, 400)
        self.assertEqual(self.ac.patch(f"/api/admin/users/{me}/", {"is_active": False}, format="json").status_code, 400)
        pk = self.staff.pk
        self.assertEqual(self.ac.patch(f"/api/admin/users/{pk}/", {"role": "root"}, format="json").status_code, 400)
        self.assertEqual(self.ac.patch(f"/api/admin/users/{pk}/", {"is_active": "no"}, format="json").status_code, 400)
        self.assertEqual(self.ac.patch(f"/api/admin/users/{pk}/", {}, format="json").status_code, 400)

    def test_audit_view_filters_and_limits(self):
        AuditLog.objects.create(action="login_failed", username_attempted="mallory", ip_address="10.0.0.9")
        AuditLog.objects.create(action="message_sent", user=self.staff, detail={"conversation_id": 1})
        all_rows = self.ac.get("/api/admin/audit/").json()
        self.assertGreaterEqual(len(all_rows), 2)
        failed = self.ac.get("/api/admin/audit/?action=login_failed").json()
        self.assertEqual([r["username_attempted"] for r in failed], ["mallory"])
        self.assertEqual(len(self.ac.get("/api/admin/audit/?limit=1").json()), 1)
        self.assertEqual([r["user"] for r in self.ac.get("/api/admin/audit/?q=sam").json()], ["sam"])