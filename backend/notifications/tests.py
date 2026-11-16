from rest_framework.test import APITestCase

from accounts.models import User
from messaging.models import Notification

from .models import NotificationPreference
from .services import create_notification


class NotificationApiTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="notification-user",
            password="Secure-Passw0rd!",
            is_active=True,
        )
        self.other_user = User.objects.create_user(
            username="other-notification-user",
            password="Secure-Passw0rd!",
            is_active=True,
        )
        self.client.force_authenticate(self.user)

    def test_anonymous_users_cannot_read_notifications(self):
        self.client.force_authenticate(user=None)

        response = self.client.get("/api/notifications/")

        self.assertEqual(response.status_code, 401)

    def test_list_only_returns_current_users_notifications(self):
        own = Notification.objects.create(user=self.user, kind="message")
        Notification.objects.create(user=self.other_user, kind="message")

        response = self.client.get("/api/notifications/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["unread"], 1)
        self.assertEqual([item["id"] for item in response.data["items"]], [own.id])

    def test_read_endpoint_marks_only_owned_notifications(self):
        own = Notification.objects.create(user=self.user, kind="message")
        other = Notification.objects.create(user=self.other_user, kind="message")

        response = self.client.post(
            "/api/notifications/read/",
            {"ids": [own.id, other.id]},
            format="json",
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data, {"updated": 1, "unread": 0})
        own.refresh_from_db()
        other.refresh_from_db()
        self.assertIsNotNone(own.read_at)
        self.assertIsNone(other.read_at)

    def test_preferences_default_to_enabled_and_update(self):
        response = self.client.get("/api/notifications/preferences/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.data,
            {"messages_enabled": True, "account_updates_enabled": True},
        )
        self.assertTrue(NotificationPreference.objects.filter(user=self.user).exists())

        response = self.client.patch(
            "/api/notifications/preferences/",
            {"messages_enabled": False},
            format="json",
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["messages_enabled"], False)
        self.assertEqual(response.data["account_updates_enabled"], True)

    def test_preferences_suppress_only_the_selected_notification_categories(self):
        NotificationPreference.objects.create(
            user=self.user,
            messages_enabled=False,
            account_updates_enabled=False,
        )

        self.assertIsNone(create_notification(self.user, Notification.Kind.MESSAGE))
        self.assertIsNone(create_notification(self.user, Notification.Kind.APPROVED))
        security_notification = create_notification(self.user, Notification.Kind.MFA_RESET)

        self.assertIsNotNone(security_notification)
        self.assertEqual(
            Notification.objects.filter(user=self.user).values_list("kind", flat=True).get(),
            Notification.Kind.MFA_RESET,
        )

    def test_invalid_read_ids_return_validation_error(self):
        response = self.client.post(
            "/api/notifications/read/",
            {"ids": []},
            format="json",
        )

        self.assertEqual(response.status_code, 400)
