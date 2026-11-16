from django.conf import settings
from django.db import models


class AuditLog(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    action = models.CharField(max_length=100, db_index=True)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="audit_events",
    )
    username_attempted = models.CharField(max_length=150, blank=True, default="")
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.CharField(max_length=500, blank=True, default="")
    detail = models.JSONField(default=dict, blank=True)

    class Meta:
        ordering = ["-created_at"]
        db_table = "audit_auditlog"

    def __str__(self):
        return f"{self.created_at} {self.action}"


class SecurityAlert(models.Model):
    """Security alerts and threats detected by the system."""
    class Severity(models.TextChoices):
        LOW = "low", "Low"
        MEDIUM = "medium", "Medium"
        HIGH = "high", "High"
        CRITICAL = "critical", "Critical"

    class Status(models.TextChoices):
        OPEN = "open", "Open"
        INVESTIGATING = "investigating", "Investigating"
        RESOLVED = "resolved", "Resolved"
        DISMISSED = "dismissed", "Dismissed"

    title = models.CharField(max_length=200)
    description = models.TextField()
    severity = models.CharField(max_length=20, choices=Severity.choices, default=Severity.MEDIUM)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.OPEN)
    alert_type = models.CharField(max_length=50)  # e.g., "brute_force", "suspicious_login", "unusual_activity"
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="security_alerts",
    )
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    metadata = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    resolved_at = models.DateTimeField(null=True, blank=True)
    resolved_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="resolved_alerts",
    )

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.severity}: {self.title}"


class LoginAttempt(models.Model):
    """Track login attempts for security monitoring."""
    username = models.CharField(max_length=150)
    ip_address = models.GenericIPAddressField()
    user_agent = models.CharField(max_length=500, blank=True, default="")
    success = models.BooleanField(default=False)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="login_attempts",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["ip_address", "created_at"]),
            models.Index(fields=["username", "created_at"]),
        ]

    def __str__(self):
        return f"{self.username} - {'Success' if self.success else 'Failed'} at {self.created_at}"


class UsageMetric(models.Model):
    """Store aggregated usage metrics for analytics."""
    class MetricType(models.TextChoices):
        DAILY_ACTIVE_USERS = "daily_active_users", "Daily Active Users"
        MESSAGES_SENT = "messages_sent", "Messages Sent"
        FILES_UPLOADED = "files_uploaded", "Files Uploaded"
        STORAGE_USED = "storage_used", "Storage Used"
        LOGINS = "logins", "Logins"
        SESSIONS = "sessions", "Sessions"

    metric_type = models.CharField(max_length=50, choices=MetricType.choices)
    value = models.BigIntegerField(default=0)
    organization = models.ForeignKey(
        "accounts.Organization",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="metrics"
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="metrics"
    )
    date = models.DateField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("metric_type", "organization", "user", "date")
        indexes = [
            models.Index(fields=["metric_type", "date"]),
            models.Index(fields=["organization", "date"]),
        ]

    def __str__(self):
        return f"{self.metric_type} - {self.value} on {self.date}"