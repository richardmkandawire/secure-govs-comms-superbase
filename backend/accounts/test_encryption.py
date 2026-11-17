from django.core.cache import cache
from rest_framework.test import APIClient, APITestCase

from .models import EncryptionKey, User
from .test_mfa import login_verified


class EncryptionDeviceTests(APITestCase):
    def setUp(self):
        cache.clear()
        self.owner = User.objects.create_user("keyowner", password="Strong-Passw0rd!", role="staff")
        self.reader = User.objects.create_user("keyreader", password="Strong-Passw0rd!", role="staff")
        self.owner.email_verified = True
        self.owner.approval_status = User.ApprovalStatus.APPROVED
        self.owner.save(update_fields=["email_verified", "approval_status"])
        self.reader.email_verified = True
        self.reader.approval_status = User.ApprovalStatus.APPROVED
        self.reader.save(update_fields=["email_verified", "approval_status"])
        login_verified(self.client, self.owner)

    def register_key(self, key_id):
        return self.client.post(
            "/api/auth/encryption/keys/",
            {"key_type": "rsa_public", "key_data": f"public-{key_id}", "key_id": key_id},
            format="json",
        )

    def test_device_keys_are_independent_and_revocation_excludes_future_encryption(self):
        first = "a" * 64
        second = "b" * 64
        self.assertEqual(self.register_key(first).status_code, 201)
        self.assertEqual(self.register_key(second).status_code, 201)
        self.assertEqual(len(self.client.get("/api/auth/encryption/keys/").json()), 2)

        reader_client = APIClient()
        login_verified(reader_client, self.reader)
        public_keys = reader_client.get(
            f"/api/auth/encryption/keys/{self.owner.id}/public/"
        )
        self.assertEqual(public_keys.status_code, 200)
        self.assertEqual(
            {key["key_id"] for key in public_keys.json()["keys"]},
            {first, second},
        )

        revoked = self.client.delete(f"/api/auth/encryption/keys/{first}/revoke/")
        self.assertEqual(revoked.status_code, 200)
        self.assertFalse(EncryptionKey.objects.get(key_id=first).is_active)
        self.assertEqual(
            [key["key_id"] for key in reader_client.get(
                f"/api/auth/encryption/keys/{self.owner.id}/public/"
            ).json()["keys"]],
            [second],
        )
        self.assertEqual(
            self.client.delete(f"/api/auth/encryption/keys/{first}/revoke/").status_code,
            404,
        )
