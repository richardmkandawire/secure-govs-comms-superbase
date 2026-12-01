import os
import secrets
import uuid

from django.conf import settings
from django.db import models
from django.utils import timezone


def shared_file_upload_path(instance, filename):
    ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    name = f"{uuid.uuid4().hex}{('.' + ext) if ext else ''}"
    return os.path.join("shared_files", name)


def generate_share_token():
    return secrets.token_urlsafe(32)


class SharedFile(models.Model):
    """A file a user has stored for controlled sharing."""

    class Classification(models.TextChoices):
        PUBLIC = "PUBLIC", "Public"
        RESTRICTED = "RESTRICTED", "Restricted"
        CONFIDENTIAL = "CONFIDENTIAL", "Confidential"

    class ScanStatus(models.TextChoices):
        PENDING = "pending", "Pending"
        CLEAN = "clean", "Clean"
        INFECTED = "infected", "Infected"
        UNCHECKED = "unchecked", "End-to-end encrypted; not scanned by server"

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="shared_files",
    )
    file = models.FileField(upload_to=shared_file_upload_path)
    original_name = models.CharField(max_length=255)
    content_type = models.CharField(max_length=100, blank=True, default="")
    size = models.PositiveIntegerField(default=0)
    description = models.CharField(max_length=500, blank=True, default="")
    classification = models.CharField(
        max_length=20, choices=Classification.choices, default=Classification.PUBLIC
    )
    is_encrypted = models.BooleanField(default=False)
    key_envelopes = models.JSONField(default=dict, blank=True)
    is_deleted = models.BooleanField(default=False)
    current_version = models.PositiveIntegerField(default=1)
    scan_status = models.CharField(
        max_length=12, choices=ScanStatus.choices, default=ScanStatus.PENDING
    )
    scan_detail = models.CharField(max_length=255, blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.original_name


class FileVersion(models.Model):
    """An immutable snapshot of a file's contents at a point in time."""

    file = models.ForeignKey(SharedFile, on_delete=models.CASCADE, related_name="versions")
    version = models.PositiveIntegerField()
    blob = models.FileField(upload_to=shared_file_upload_path)
    size = models.PositiveIntegerField(default=0)
    content_type = models.CharField(max_length=100, blank=True, default="")
    is_encrypted = models.BooleanField(default=False)
    key_envelopes = models.JSONField(default=dict, blank=True)
    note = models.CharField(max_length=255, blank=True, default="")
    uploaded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="file_versions",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-version"]
        unique_together = ("file", "version")

    def __str__(self):
        return f"{self.file.original_name} v{self.version}"


class FileShare(models.Model):
    """Grants one user (or anyone with the link) access to a SharedFile."""

    class Access(models.TextChoices):
        VIEW = "view", "View only"
        DOWNLOAD = "download", "Download"

    file = models.ForeignKey(SharedFile, on_delete=models.CASCADE, related_name="shares")
    shared_with = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="file_shares_received",
        null=True,
        blank=True,
    )
    token = models.CharField(max_length=64, unique=True, default=generate_share_token)
    access = models.CharField(max_length=10, choices=Access.choices, default=Access.DOWNLOAD)
    expires_at = models.DateTimeField(null=True, blank=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="file_shares_created",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    accessed_count = models.PositiveIntegerField(default=0)
    last_accessed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]

    @property
    def is_expired(self):
        return self.expires_at is not None and self.expires_at <= timezone.now()

    @property
    def is_link_share(self):
        return self.shared_with_id is None

    def __str__(self):
        target = self.shared_with.username if self.shared_with_id else "link"
        return f"{self.file.original_name} -> {target}"
