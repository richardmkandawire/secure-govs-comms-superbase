from django.core.cache import cache
from rest_framework.test import APIClient, APITestCase

from audit.models import AuditLog
from .models import User

PW = "Str0ng-Passw0rd!x"
PAYLOAD = {
    "username": "newstaff", "first_name": "Grace", "last_name": "Banda",
    "email": "grace@example.org", "department": "Finance",
    "password": PW, "password_confirm": PW, "consent": True,
}


class RegistrationTests(APITestCase):
    def setUp(self):
        cache.clear()

    def register(self, **overrides):
        return self.client.post("/api/auth/register/", {**PAYLOAD, **overrides}, format="json")

    def login(self, password=PW):
        return APIClient().post("/api/auth/login/", {"username": "newstaff", "password": password}, format="json")

    def test_registration_creates_pending_inactive_citizen(self):
        r = self.register()
        self.assertEqual(r.status_code, 201, r.content)
        u = User.objects.get(username="newstaff")
        self.assertEqual((u.approval_status, u.is_active, u.role), ("pending", False, "citizen"))
        self.assertIsNotNone(u.consent_at)
        self.assertTrue(u.check_password(PW))
        self.assertTrue(AuditLog.objects.filter(action="registration_submitted").exists())

    def test_cannot_register_as_admin_or_pre_approved(self):
        self.register(role="admin", is_staff=True, is_superuser=True, is_active=True, approval_status="approved")
        u = User.objects.get(username="newstaff")
        self.assertEqual((u.role, u.is_staff, u.is_superuser, u.is_active, u.approval_status),
                         ("citizen", False, False, False, "pending"))

    def test_pending_user_cannot_sign_in_but_gets_a_clear_message(self):
        self.register()
        r = self.login()
        self.assertEqual(r.status_code, 403)
        self.assertIn("awaiting", r.json()["detail"])

    def test_active_pending_user_cannot_sign_in(self):
        self.register()
        User.objects.filter(username="newstaff").update(is_active=True, email_verified=True)
        r = self.login()
        self.assertEqual(r.status_code, 403)
        self.assertIn("awaiting administrator approval", r.json()["detail"])

    def test_existing_session_for_pending_user_is_ended(self):
        self.register()
        user = User.objects.get(username="newstaff")
        user.is_active = True
        user.save(update_fields=["is_active"])
        client = APIClient()
        client.force_login(user, backend="django.contrib.auth.backends.ModelBackend")

        response = client.get("/api/auth/me/")

        self.assertEqual(response.status_code, 403)
        self.assertIn("awaiting administrator approval", response.json()["detail"])
        self.assertEqual(client.get("/api/auth/me/").status_code, 401)

    def test_wrong_password_on_pending_account_reveals_nothing(self):
        self.register()
        r = self.login(password="Wrong-Passw0rd!x")
        self.assertEqual(r.status_code, 401)
        self.assertEqual(r.json()["detail"], "Invalid credentials.")

    def test_approved_user_can_sign_in(self):
        self.register()
        u = User.objects.get(username="newstaff")
        u.approval_status, u.is_active, u.role = "approved", True, "staff"
        u.save()
        r = self.login()
        self.assertEqual(r.status_code, 200)

    def test_rejected_user_gets_rejection_message(self):
        self.register()
        User.objects.filter(username="newstaff").update(approval_status="rejected")
        r = self.login()
        self.assertEqual(r.status_code, 403)
        self.assertIn("not approved", r.json()["detail"])

    def test_validation_rules(self):
        self.assertEqual(self.register(password="short", password_confirm="short").status_code, 400)
        self.assertEqual(self.register(password_confirm="Different-Passw0rd!x").status_code, 400)
        self.assertEqual(self.register(consent=False).status_code, 400)
        self.assertEqual(self.register(email="not-an-email").status_code, 400)
        self.assertEqual(self.register(password="newstaff12345", password_confirm="newstaff12345").status_code, 400)
        self.assertFalse(User.objects.filter(username="newstaff").exists())

    def test_duplicate_username_and_email_rejected(self):
        self.assertEqual(self.register().status_code, 201)
        self.assertEqual(self.register(email="other@example.org", username="NEWSTAFF").status_code, 400)
        self.assertEqual(self.register(username="someoneelse", email="GRACE@example.org").status_code, 400)

    def test_admin_can_approve_from_the_admin_page(self):
        self.register()
        root = User.objects.create_superuser("root", password=PW)
        c = APIClient(); c.force_login(root, backend="django.contrib.auth.backends.ModelBackend")
        pk = User.objects.get(username="newstaff").pk
        c.post("/admin/accounts/user/", {"action": "approve_registrations", "_selected_action": [pk]})
        u = User.objects.get(pk=pk)
        self.assertEqual((u.approval_status, u.is_active), ("approved", True))
        self.assertTrue(AuditLog.objects.filter(action="registration_approved", user=root).exists())