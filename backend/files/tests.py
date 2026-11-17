from django.core.cache import cache
from django.core.files.uploadedfile import SimpleUploadedFile
from rest_framework.test import APITestCase

from accounts.models import User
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
