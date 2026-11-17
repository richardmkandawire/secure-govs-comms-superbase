import os
import uuid
from django.conf import settings
from django.db import models


def attachment_upload_path(instance, filename):
    """Generates a unique path for uploaded attachments."""
    ext = filename.split('.')[-1]
    filename = f"{uuid.uuid4().hex}.{ext}"
    return os.path.join('attachments', filename)


class Channel(models.Model):
    """From your ERD: communication_channel."""
    channel_name = models.CharField(max_length=255)
    is_encrypted = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.channel_name


class Conversation(models.Model):
    """A thread between participants (used by consumers, views, notifications)."""
    subject = models.CharField(max_length=200)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="conversations_started",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-updated_at"]

    def __str__(self):
        return self.subject


class Participant(models.Model):
    """Who is in a conversation, and when they last read it."""
    conversation = models.ForeignKey(
        Conversation,
        on_delete=models.CASCADE,
        related_name="memberships",
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="conversation_memberships",
    )
    last_read_at = models.DateTimeField(null=True, blank=True)
    joined_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("conversation", "user")

    def __str__(self):
        return f"{self.user.username} in conversation {self.conversation_id}"


class Message(models.Model):
    """A message inside a conversation, or in a channel (both supported)."""
    class Classification(models.TextChoices):
        PUBLIC = "PUBLIC", "Public"
        RESTRICTED = "RESTRICTED", "Restricted"
        CONFIDENTIAL = "CONFIDENTIAL", "Confidential"

    conversation = models.ForeignKey(
        Conversation,
        on_delete=models.CASCADE,
        related_name="messages",
        null=True,
        blank=True,
    )
    channel = models.ForeignKey(
        Channel,
        on_delete=models.CASCADE,
        related_name="messages",
        null=True,
        blank=True,
    )
    reply_to = models.ForeignKey(
        "self",
        on_delete=models.CASCADE,
        related_name="replies",
        null=True,
        blank=True,
    )
    sender = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="sent_messages",
    )
    recipient = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="received_messages",
        null=True,
        blank=True,
    )
    subject = models.CharField(max_length=255, blank=True, default="No Subject")
    body = models.TextField(blank=True, default="")
    encrypted_body = models.TextField(blank=True, default="")  # E2E encrypted content
    encrypted_payload = models.TextField(blank=True, default="")
    signature = models.CharField(max_length=512, blank=True, null=True)
    encryption_key_id = models.CharField(max_length=100, blank=True, null=True)  # Key ID used for encryption
    is_encrypted = models.BooleanField(default=False)  # Whether message uses E2E encryption
    classification = models.CharField(
        max_length=20, choices=Classification.choices, default=Classification.PUBLIC
    )
    is_official_record = models.BooleanField(default=False)
    pinned = models.BooleanField(default=False)
    edited = models.BooleanField(default=False)
    edited_at = models.DateTimeField(null=True, blank=True)
    deleted = models.BooleanField(default=False)
    deleted_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at"]

    def __str__(self):
        return f"Message from {self.sender.username}"


class OfficialRecord(models.Model):
    """Immutable archive snapshot containing ciphertext and non-content metadata."""
    message_id_snapshot = models.PositiveBigIntegerField(unique=True)
    conversation_id_snapshot = models.PositiveBigIntegerField()
    sender_username = models.CharField(max_length=150)
    classification = models.CharField(max_length=20, choices=Message.Classification.choices)
    encrypted_payload = models.TextField()
    created_at_snapshot = models.DateTimeField()
    archived_at = models.DateTimeField()
    previous_hash = models.CharField(max_length=64, blank=True, default="")
    chain_hash = models.CharField(max_length=64, unique=True)

    class Meta:
        ordering = ["id"]

    def save(self, *args, **kwargs):
        from django.core.exceptions import ValidationError

        if self.pk and type(self).objects.filter(pk=self.pk).exists():
            raise ValidationError("Official records are immutable.")
        return super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        from django.core.exceptions import ValidationError

        raise ValidationError("Official records cannot be deleted.")


class Attachment(models.Model):
    """Files uploaded alongside a message."""
    message = models.ForeignKey(
        Message,
        on_delete=models.CASCADE,
        related_name="attachments",
    )
    # Restored the custom upload path function
    file = models.FileField(upload_to=attachment_upload_path) 
    original_name = models.CharField(max_length=255)
    content_type = models.CharField(max_length=100, blank=True, default="")
    size = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.original_name


class MessageReaction(models.Model):
    """Emoji reactions to messages."""
    REACTION_CHOICES = [
        ("👍", "thumbs_up"),
        ("❤️", "heart"),
        ("😂", "laugh"),
        ("😮", "wow"),
        ("😢", "sad"),
        ("😡", "angry"),
        ("🎉", "celebrate"),
        ("🤔", "thinking"),
    ]

    message = models.ForeignKey(
        Message,
        on_delete=models.CASCADE,
        related_name="reactions",
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="reactions",
    )
    emoji = models.CharField(max_length=10, choices=REACTION_CHOICES)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("message", "user", "emoji")
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.user.username} reacted {self.emoji} to message {self.message_id}"


class StarredMessage(models.Model):
    """Messages starred by users for quick access."""
    message = models.ForeignKey(
        Message,
        on_delete=models.CASCADE,
        related_name="stars",
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="starred_messages",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("message", "user")
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.user.username} starred message {self.message_id}"


class Notification(models.Model):
    """Required by accounts/mfa_views.py and messaging/notifications.py."""
    class Kind(models.TextChoices):
        MESSAGE = "message", "New Message"
        APPROVED = "approved", "Registration Approved"
        REJECTED = "rejected", "Registration Rejected"
        MFA_RESET = "mfa_reset", "MFA Reset by Admin"
        SYSTEM = "system", "System Notification"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="notifications",
    )
    kind = models.CharField(max_length=20, choices=Kind.choices, default=Kind.SYSTEM)
    payload = models.JSONField(default=dict, blank=True)
    read_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.kind} → {self.user.username}"