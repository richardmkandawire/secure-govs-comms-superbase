import secrets
import uuid

from django.contrib.auth.hashers import check_password
from django.db import models
from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.utils import timezone
from django_otp.models import Device


class CustomUserManager(BaseUserManager):
    """Define a model manager for User model with no username field."""
    def create_user(self, username, email=None, password=None, **extra_fields):
        if not username:
            raise ValueError('The Username field must be set')
        email = self.normalize_email(email) if email else ""
        user = self.model(username=username, email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, username, email=None, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)

        if extra_fields.get('is_staff') is not True:
            raise ValueError('Superuser must have is_staff=True.')
        if extra_fields.get('is_superuser') is not True:
            raise ValueError('Superuser must have is_superuser=True.')

        return self.create_user(username, email, password, **extra_fields)


class Department(models.Model):
    name = models.CharField(max_length=100, unique=True)
    code = models.CharField(max_length=20, blank=True, null=True)

    def __str__(self):
        return self.name


class Organization(models.Model):
    """Multi-tenant organization model."""
    class Plan(models.TextChoices):
        FREE = "free", "Free"
        PROFESSIONAL = "professional", "Professional"
        ENTERPRISE = "enterprise", "Enterprise"

    class Status(models.TextChoices):
        ACTIVE = "active", "Active"
        SUSPENDED = "suspended", "Suspended"
        TRIAL = "trial", "Trial"

    name = models.CharField(max_length=200, unique=True)
    slug = models.SlugField(max_length=100, unique=True)
    plan = models.CharField(max_length=20, choices=Plan.choices, default=Plan.FREE)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.TRIAL)
    max_users = models.PositiveIntegerField(default=10)
    max_storage_gb = models.PositiveIntegerField(default=5)
    logo_url = models.URLField(blank=True, null=True)
    description = models.TextField(blank=True)
    # Password policy settings for organization
    password_min_length = models.PositiveIntegerField(default=8)
    password_require_uppercase = models.BooleanField(default=True)
    password_require_lowercase = models.BooleanField(default=True)
    password_require_digit = models.BooleanField(default=True)
    password_require_special = models.BooleanField(default=True)
    password_rotation_days = models.PositiveIntegerField(default=90)  # Days before password must be changed
    password_history_count = models.PositiveIntegerField(default=5)  # Number of old passwords to remember
    # Session timeout settings
    session_timeout_minutes = models.PositiveIntegerField(default=60)  # Session timeout in minutes
    enable_idle_timeout = models.BooleanField(default=True)
    idle_timeout_minutes = models.PositiveIntegerField(default=30)  # Idle timeout in minutes
    # Multi-factor authentication policy
    mfa_enforced = models.BooleanField(default=False)
    mfa_required_roles = models.JSONField(default=list, blank=True)  # subset of User.Role values
    mfa_grace_days = models.PositiveIntegerField(default=7)
    mfa_grace_started_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name


def profile_picture_upload_path(instance, _filename):
    return f"profile-pictures/{instance.pk}/{uuid.uuid4().hex}.jpg"


class User(AbstractUser):
    """
    Custom User model that replaces Django's default.
    Matches the requirements of admin_views, profile_views, and messaging.
    """
    class Role(models.TextChoices):
        ADMIN = "admin", "Administrator"
        DEPT_HEAD = "dept_head", "Department Head"
        STAFF = "staff", "Staff"
        CITIZEN = "citizen", "Citizen"

    class ApprovalStatus(models.TextChoices):
        PENDING = "pending", "Pending"
        APPROVED = "approved", "Approved"
        REJECTED = "rejected", "Rejected"

    # Core fields required by your admin and profile views
    role = models.CharField(max_length=20, choices=Role.choices, default=Role.CITIZEN)
    department = models.ForeignKey(Department, on_delete=models.SET_NULL, null=True, blank=True)
    organization = models.ForeignKey(Organization, on_delete=models.SET_NULL, null=True, blank=True, related_name="members")
    approval_status = models.CharField(max_length=20, choices=ApprovalStatus.choices, default=ApprovalStatus.PENDING)

    # Required by registration and email verification views
    consent_at = models.DateTimeField(null=True, blank=True)
    email_verified = models.BooleanField(default=False)
    email_verification_sent_at = models.DateTimeField(null=True, blank=True)
    profile_picture = models.ImageField(upload_to=profile_picture_upload_path, blank=True)

    # Fields from your ERD (Clearance and Biometrics)
    CLEARANCE_CHOICES = (
        ('LOW', 'Public'),
        ('MEDIUM', 'Restricted'),
        ('HIGH', 'Confidential'),
    )
    clearance_level = models.CharField(max_length=10, choices=CLEARANCE_CHOICES, default='LOW')
    is_biometric_verified = models.BooleanField(default=False)
    biometric_timeout_minutes = models.PositiveIntegerField(default=30)  # Re-verify after X minutes of inactivity
    last_biometric_verify = models.DateTimeField(null=True, blank=True)
    require_mfa_for_sensitive_actions = models.BooleanField(default=True)  # Require MFA for sensitive actions

    objects = CustomUserManager()

    def __str__(self):
        return self.username


class MFAAuthenticator(models.Model):
    """
    From your ERD (mfa_authenticator table)
    """
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='mfa')
    device_type = models.CharField(max_length=50, default='Mobile')
    secret_key = models.CharField(max_length=255)
    confirmed = models.BooleanField(default=False)

    def __str__(self):
        return f"MFA for {self.user.username}"


class FaceTemplate(models.Model):
    """
    Required by face_views.py and mfa.py for biometric authentication.
    """
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='face_template')
    name = models.CharField(max_length=100, default="Face")
    confirmed = models.BooleanField(default=True)
    template = models.BinaryField() # Stores the encrypted Fernet blob
    last_used_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"Face Template for {self.user.username}"


class Passkey(models.Model):
    """
    Required by passkey_views.py and mfa.py for WebAuthn support.
    """
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='passkeys')
    name = models.CharField(max_length=100, default="Passkey")
    confirmed = models.BooleanField(default=True)
    credential_id = models.CharField(max_length=255, unique=True)
    public_key = models.BinaryField()
    sign_count = models.PositiveIntegerField(default=0)
    transports = models.JSONField(default=list, blank=True)
    last_used_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"Passkey for {self.user.username}"


class VerifiedFactorDevice(Device):
    """Unconfirmed django-otp device used only to persist successful face/passkey checks."""

    name = models.CharField(max_length=64, default="verified-factor")


class Permission(models.Model):
    """Granular permissions for RBAC system."""
    class Module(models.TextChoices):
        MESSAGING = "messaging", "Messaging"
        FILES = "files", "File Management"
        USERS = "users", "User Management"
        AUDIT = "audit", "Audit Logs"
        SECURITY = "security", "Security Settings"
        ANALYTICS = "analytics", "Analytics"

    class Action(models.TextChoices):
        VIEW = "view", "View"
        CREATE = "create", "Create"
        EDIT = "edit", "Edit"
        DELETE = "delete", "Delete"
        EXPORT = "export", "Export"
        ADMIN = "admin", "Full Admin"

    name = models.CharField(max_length=100, unique=True)
    module = models.CharField(max_length=20, choices=Module.choices)
    action = models.CharField(max_length=20, choices=Action.choices)
    description = models.TextField(blank=True)

    class Meta:
        unique_together = ("module", "action")

    def __str__(self):
        return f"{self.module}.{self.action}"


class RolePermission(models.Model):
    """Assign permissions to user roles."""
    role = models.CharField(max_length=20, choices=User.Role.choices)
    permission = models.ForeignKey(Permission, on_delete=models.CASCADE, related_name="role_assignments")
    granted_at = models.DateTimeField(auto_now_add=True)
    granted_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="granted_permissions"
    )

    class Meta:
        unique_together = ("role", "permission")

    def __str__(self):
        return f"{self.role} - {self.permission}"


class UserPermission(models.Model):
    """Direct permission assignments to users (overrides role permissions)."""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="direct_permissions")
    permission = models.ForeignKey(Permission, on_delete=models.CASCADE, related_name="user_assignments")
    granted = models.BooleanField(default=True)
    granted_at = models.DateTimeField(auto_now_add=True)
    granted_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="assigned_permissions"
    )

    class Meta:
        unique_together = ("user", "permission")

    def __str__(self):
        return f"{self.user.username} - {self.permission} ({'granted' if self.granted else 'revoked'})"


class UserSession(models.Model):
    """Track active user sessions for device management."""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="sessions")
    session_key = models.CharField(max_length=255, unique=True)
    ip_address = models.GenericIPAddressField()
    user_agent = models.CharField(max_length=500, blank=True, default="")
    device_type = models.CharField(max_length=100, blank=True, default="Unknown")
    device_name = models.CharField(max_length=255, blank=True, default="")
    location = models.CharField(max_length=255, blank=True, default="")
    is_active = models.BooleanField(default=True)
    last_activity = models.DateTimeField(auto_now=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-last_activity"]

    def __str__(self):
        return f"{self.user.username} - {self.device_name or self.device_type}"


class OrganizationMember(models.Model):
    """Track organization membership with organization-specific roles."""
    class OrgRole(models.TextChoices):
        OWNER = "owner", "Owner"
        ADMIN = "admin", "Admin"
        MEMBER = "member", "Member"
        GUEST = "guest", "Guest"

    class MemberStatus(models.TextChoices):
        ACTIVE = "active", "Active"
        INVITED = "invited", "Invited"
        SUSPENDED = "suspended", "Suspended"
        REMOVED = "removed", "Removed"

    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name="org_members")
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="org_memberships")
    role = models.CharField(max_length=20, choices=OrgRole.choices, default=OrgRole.MEMBER)
    status = models.CharField(max_length=20, choices=MemberStatus.choices, default=MemberStatus.ACTIVE)
    invited_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name="invited_members")
    joined_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ("organization", "user")

    def __str__(self):
        return f"{self.user.username} - {self.organization.name} ({self.role})"


class EncryptionKey(models.Model):
    """Store user's public encryption keys for E2E encryption."""
    class KeyType(models.TextChoices):
        RSA_PUBLIC = "rsa_public", "RSA Public Key"
        RSA_PRIVATE = "rsa_private", "RSA Private Key"

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="encryption_keys")
    key_type = models.CharField(max_length=20, choices=KeyType.choices)
    key_data = models.TextField()  # PEM or Base64 encoded key
    key_id = models.CharField(max_length=100, unique=True)  # Key fingerprint/ID
    created_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        unique_together = ("user", "key_type", "key_id")


class HashedOTPDevice(Device):
    """Shared verification behavior for email and SMS one-time codes."""

    class Meta:
        abstract = True

    def verify_token(self, token):
        supplied = str(token or "")
        if len(supplied) != 6 or not supplied.isascii() or not supplied.isdigit():
            return False
        if (timezone.now() - self.created_at).total_seconds() > 600:
            return False

        valid = check_password(supplied, self.key) or (
            len(self.key) == 6 and secrets.compare_digest(supplied, self.key)
        )
        if not valid:
            return False

        self.key = ""
        self.last_used_at = timezone.now()
        self.save(update_fields=["key", "last_used_at"])
        return True


class EmailOTPDevice(HashedOTPDevice):
    """Email-based OTP for 2FA."""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="email_otp_devices")
    name = models.CharField(max_length=64, default="email")
    email = models.EmailField()
    key = models.CharField(max_length=128, blank=True)
    confirmed = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    last_used_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.email} - {'✓' if self.confirmed else '✗'}"


class SMSDevice(HashedOTPDevice):
    """SMS-based OTP for 2FA."""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="sms_devices")
    name = models.CharField(max_length=64, default="sms")
    phone_number = models.CharField(max_length=20)
    key = models.CharField(max_length=128, blank=True)
    confirmed = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    last_used_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.phone_number} - {'✓' if self.confirmed else '✗'}"


class IPWhitelist(models.Model):
    """Store allowed IP ranges for organization or global access control."""
    class WhitelistType(models.TextChoices):
        GLOBAL = "global", "Global"
        ORGANIZATION = "organization", "Organization"

    whitelist_type = models.CharField(max_length=20, choices=WhitelistType.choices, default=WhitelistType.GLOBAL)
    organization = models.ForeignKey(
        Organization,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="ip_whitelists"
    )
    ip_address = models.GenericIPAddressField()
    cidr = models.PositiveIntegerField(default=32)  # CIDR prefix length
    description = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    created_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="created_whitelists"
    )

    class Meta:
        unique_together = ("whitelist_type", "organization", "ip_address", "cidr")

    def __str__(self):
        org = f" {self.organization.name}" if self.organization else ""
        return f"{self.ip_address}/{self.cidr}{org}"


class PasswordHistory(models.Model):
    """Track user password history for rotation policies."""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="password_history")
    password_hash = models.CharField(max_length=255)  # Store hashed password
    changed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-changed_at"]

    def __str__(self):
        return f"{self.user.username} - {self.changed_at}"