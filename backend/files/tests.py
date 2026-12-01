import json

from django.core.cache import cache
from django.core.files.uploadedfile import SimpleUploadedFile
from rest_framework.test import APITestCase

from accounts.models import EncryptionKey, User
from accounts.permissions import grant_permission_to_role
from accounts.test_mfa import login_verified

from .models import FileShare, SharedFile


class ClassificationAccessTests(APITestCase):
    def setUp(self):
        cache.clear()
        grant_permission_to_role(User.Role.STAFF, "files", "view")
        grant_permission_to_role(User.Role.STAFF, "files", "create")
        self.low = User.objects.create_user("lowclearance", password="Strong-Passw0rd!", role="staff")
        self.high = User.objects.create_user("highclearance", password="Strong-Passw0rd!", role="staff")
        self.low.email_verified = self.high.email_verified = True
        self.low.approval_status = self.high.approval_status = User.ApprovalStatus.APPROVED
        self.low.save(update_fields=["email_verified", "approval_status"])
        self.high.clearance_level = "HIGH"
        self.high.save(update_fields=["email_verified", "approval_status", "clearance_level"])
        login_verified(self.low_client, self.low)
        login_verified(self.high_client, self.high)

    def register_key(self, user, key_id):
        return EncryptionKey.objects.create(
            user=user,
            key_type=EncryptionKey.KeyType.RSA_PUBLIC,
            key_data=f"public-{key_id}",
            key_id=key_id,
        )

    @property
    def low_client(self):
        if not hasattr(self, "_low_client"):
            from rest_framework.test import APIClient
            self._low_client = APIClient()
        return self._low_client

    @property
    def high_client(self):
        if not hasattr(self, "_high_client"):
            from rest_framework.test import APIClient
            self._high_client = APIClient()
        return self._high_client

    def test_low_clearance_cannot_upload_or_open_restricted_files(self):
        denied = self.low_client.post(
            "/api/files/",
            {
                "file": SimpleUploadedFile(
                    "report.txt", b"confidential data", content_type="text/plain"
                ),
                "classification": "RESTRICTED",
            },
            format="multipart",
        )
        self.assertEqual(denied.status_code, 403)
        self.assertFalse(SharedFile.objects.exists())

        obj = SharedFile.objects.create(
            owner=self.high,
            file="classified/report.pdf",
            original_name="report.pdf",
            content_type="application/pdf",
            size=10,
            classification=SharedFile.Classification.CONFIDENTIAL,
        )
        self.assertEqual(self.low_client.get("/api/files/").json(), [])
        self.assertEqual(self.low_client.get(f"/api/files/{obj.id}/").status_code, 404)
        self.assertEqual(
            self.low_client.get(f"/api/files/{obj.id}/download/").status_code,
            404,
        )

    def test_classified_files_cannot_be_shared_with_lower_clearance_or_open_links(self):
        obj = SharedFile.objects.create(
            owner=self.high,
            file="classified/report.pdf",
            original_name="report.pdf",
            content_type="application/pdf",
            size=10,
            classification=SharedFile.Classification.RESTRICTED,
        )
        denied = self.high_client.post(
            "/api/files/shares/",
            {"file_id": obj.id, "user_id": self.low.id},
            format="json",
        )
        self.assertEqual(denied.status_code, 403)
        self.assertFalse(FileShare.objects.filter(file=obj).exists())

        open_link = self.high_client.post(
            "/api/files/shares/",
            {"file_id": obj.id},
            format="json",
        )
        self.assertEqual(open_link.status_code, 400)

    def test_e2e_upload_stores_ciphertext_and_is_never_reported_clean(self):
        key_id = "owner-device-key"
        self.register_key(self.high, key_id)
        ciphertext = b"x" * 31  # 3 bytes of source plus AES-GCM's 28-byte overhead.
        response = self.high_client.post(
            "/api/files/",
            {
                "file": SimpleUploadedFile(
                    "encrypted.bin", ciphertext, content_type="application/octet-stream"
                ),
                "is_encrypted": "true",
                "original_name": "brief.txt",
                "original_content_type": "text/plain",
                "original_size": "3",
                "key_envelopes": json.dumps({key_id: "wrapped-owner-key"}),
                "classification": "CONFIDENTIAL",
            },
            format="multipart",
        )
        self.assertEqual(response.status_code, 201, response.content)
        saved = SharedFile.objects.get(pk=response.json()["id"])
        with saved.file.open("rb") as stored:
            self.assertEqual(stored.read(), ciphertext)
        self.assertTrue(saved.is_encrypted)
        self.assertEqual(saved.scan_status, SharedFile.ScanStatus.UNCHECKED)
        self.assertEqual(saved.size, 3)
        self.assertEqual(response.json()["key_envelopes"], {key_id: "wrapped-owner-key"})

    def test_e2e_upload_requires_envelopes_for_all_active_owner_devices(self):
        self.register_key(self.high, "owner-device-key")
        response = self.high_client.post(
            "/api/files/",
            {
                "file": SimpleUploadedFile(
                    "encrypted.bin", b"x" * 28, content_type="application/octet-stream"
                ),
                "is_encrypted": "true",
                "original_name": "empty.txt",
                "original_content_type": "text/plain",
                "original_size": "0",
                "key_envelopes": json.dumps({}),
                "classification": "PUBLIC",
            },
            format="multipart",
        )
        self.assertEqual(response.status_code, 400)
        self.assertFalse(SharedFile.objects.exists())

    def test_new_plaintext_upload_is_rejected(self):
        response = self.high_client.post(
            "/api/files/",
            {
                "file": SimpleUploadedFile(
                    "plain.txt", b"secret", content_type="text/plain"
                ),
                "classification": "PUBLIC",
            },
            format="multipart",
        )
        self.assertEqual(response.status_code, 400)
        self.assertFalse(SharedFile.objects.exists())

    def test_e2e_share_requires_recipient_device_envelopes_and_rejects_open_links(self):
        owner_key = "owner-device-key"
        self.register_key(self.high, owner_key)
        recipient = User.objects.create_user("otherhigh", password="Strong-Passw0rd!", role="staff")
        recipient.email_verified = True
        recipient.approval_status = User.ApprovalStatus.APPROVED
        recipient.clearance_level = "HIGH"
        recipient.save(update_fields=["email_verified", "approval_status", "clearance_level"])
        recipient_key = "recipient-device-key"
        self.register_key(recipient, recipient_key)
        obj = SharedFile.objects.create(
            owner=self.high,
            file="encrypted/file.bin",
            original_name="brief.txt",
            content_type="text/plain",
            size=3,
            classification=SharedFile.Classification.CONFIDENTIAL,
            is_encrypted=True,
            key_envelopes={str(self.high.id): {owner_key: "wrapped-owner-key"}},
            scan_status=SharedFile.ScanStatus.UNCHECKED,
        )

        missing = self.high_client.post(
            "/api/files/shares/",
            {"file_id": obj.id, "user_id": recipient.id},
            format="json",
        )
        self.assertEqual(missing.status_code, 400)
        self.assertFalse(FileShare.objects.filter(file=obj).exists())

        shared = self.high_client.post(
            "/api/files/shares/",
            {
                "file_id": obj.id,
                "user_id": recipient.id,
                "recipient_key_envelopes": {recipient_key: "wrapped-recipient-key"},
            },
            format="json",
        )
        self.assertEqual(shared.status_code, 201, shared.content)
        obj.refresh_from_db()
        self.assertEqual(
            obj.key_envelopes[str(recipient.id)],
            {recipient_key: "wrapped-recipient-key"},
        )
        from rest_framework.test import APIClient
        recipient_client = APIClient()
        login_verified(recipient_client, recipient)
        listed = recipient_client.get("/api/files/")
        self.assertEqual(listed.status_code, 200)
        recipient_file = next(item for item in listed.json() if item["id"] == obj.id)
        self.assertEqual(
            recipient_file["key_envelopes"],
            {recipient_key: "wrapped-recipient-key"},
        )

        revoked = self.high_client.delete(f"/api/files/shares/{shared.json()['id']}/")
        self.assertEqual(revoked.status_code, 200)
        obj.refresh_from_db()
        self.assertNotIn(str(recipient.id), obj.key_envelopes)

        open_link = self.high_client.post(
            "/api/files/shares/", {"file_id": obj.id}, format="json"
        )
        self.assertEqual(open_link.status_code, 400)
