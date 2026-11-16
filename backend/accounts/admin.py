from django.contrib import admin, messages
from django.contrib.auth.admin import UserAdmin

from audit.utils import log_event
from .models import (
    User, Permission, RolePermission, UserPermission, UserSession, Organization,
    OrganizationMember, EncryptionKey, IPWhitelist, PasswordHistory,
    EmailOTPDevice, SMSDevice
)


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (
        ("Institution", {"fields": ("role", "department", "organization")}),
        ("Registration", {"fields": ("approval_status", "consent_at", "email_verified")}),
        ("Security", {"fields": ("clearance_level", "is_biometric_verified")}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ("Institution", {"fields": ("role", "department", "organization")}),
    )
    readonly_fields = UserAdmin.readonly_fields + ("consent_at",)
    list_display = ("username", "email", "role", "department", "organization", "approval_status", "is_active")
    list_filter = UserAdmin.list_filter + ("approval_status", "role", "organization")
    actions = ["approve_registrations", "reject_registrations"]

    @admin.action(description="Approve selected registrations (set the role first!)")
    def approve_registrations(self, request, queryset):
        count = 0
        for user in queryset.exclude(approval_status=User.ApprovalStatus.APPROVED):
            user.approval_status = User.ApprovalStatus.APPROVED
            user.is_active = True
            user.save(update_fields=["approval_status", "is_active"])
            try:
                log_event(
                    request,
                    "registration_approved",
                    user=request.user,
                    target_username=user.username,
                    role=user.role,
                )
            except Exception:
                pass
            count += 1
        self.message_user(request, f"{count} registration(s) approved.", messages.SUCCESS)

    @admin.action(description="Reject selected registrations")
    def reject_registrations(self, request, queryset):
        count = 0
        for user in queryset.exclude(approval_status=User.ApprovalStatus.REJECTED):
            user.approval_status = User.ApprovalStatus.REJECTED
            user.is_active = False
            user.save(update_fields=["approval_status", "is_active"])
            try:
                log_event(
                    request,
                    "registration_rejected",
                    user=request.user,
                    target_username=user.username,
                )
            except Exception:
                pass
            count += 1
        self.message_user(request, f"{count} registration(s) rejected.", messages.WARNING)

    def save_model(self, request, obj, form, change):
        if not change and request.user.is_superuser:
            obj.email_verified = True
        super().save_model(request, obj, form, change)


@admin.register(Permission)
class PermissionAdmin(admin.ModelAdmin):
    list_display = ("name", "module", "action", "description")
    list_filter = ("module", "action")
    search_fields = ("name", "description")


@admin.register(RolePermission)
class RolePermissionAdmin(admin.ModelAdmin):
    list_display = ("role", "permission", "granted_at", "granted_by")
    list_filter = ("role", "permission__module")
    raw_id_fields = ("granted_by",)


@admin.register(UserPermission)
class UserPermissionAdmin(admin.ModelAdmin):
    list_display = ("user", "permission", "granted", "granted_at", "granted_by")
    list_filter = ("granted", "permission__module")
    raw_id_fields = ("user", "granted_by")


@admin.register(UserSession)
class UserSessionAdmin(admin.ModelAdmin):
    list_display = ("user", "device_name", "device_type", "ip_address", "is_active", "last_activity")
    list_filter = ("is_active", "device_type", "created_at")
    search_fields = ("user__username", "ip_address", "device_name")
    actions = ["revoke_sessions"]

    @admin.action(description="Revoke selected sessions")
    def revoke_sessions(self, request, queryset):
        count = queryset.update(is_active=False)
        self.message_user(request, f"{count} session(s) revoked.", messages.SUCCESS)


@admin.register(Organization)
class OrganizationAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "plan", "status", "max_users", "max_storage_gb", "created_at")
    list_filter = ("plan", "status", "created_at")
    search_fields = ("name", "slug")


@admin.register(OrganizationMember)
class OrganizationMemberAdmin(admin.ModelAdmin):
    list_display = ("user", "organization", "role", "status", "joined_at")
    list_filter = ("role", "status", "joined_at")
    search_fields = ("user__username", "organization__name")
    raw_id_fields = ("user", "organization", "invited_by")


@admin.register(EncryptionKey)
class EncryptionKeyAdmin(admin.ModelAdmin):
    list_display = ("user", "key_type", "key_id", "is_active", "created_at")
    list_filter = ("key_type", "is_active", "created_at")
    search_fields = ("user__username", "key_id")
    readonly_fields = ("created_at",)


@admin.register(IPWhitelist)
class IPWhitelistAdmin(admin.ModelAdmin):
    list_display = ("whitelist_type", "organization", "ip_address", "cidr", "description", "created_at")
    list_filter = ("whitelist_type", "created_at")
    search_fields = ("ip_address", "description")
    raw_id_fields = ("organization", "created_by")


@admin.register(PasswordHistory)
class PasswordHistoryAdmin(admin.ModelAdmin):
    list_display = ("user", "changed_at")
    list_filter = ("changed_at",)
    search_fields = ("user__username",)
    readonly_fields = ("changed_at",)

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False


@admin.register(EmailOTPDevice)
class EmailOTPDeviceAdmin(admin.ModelAdmin):
    list_display = ("user", "email", "confirmed", "created_at", "last_used_at")
    list_filter = ("confirmed", "created_at")
    search_fields = ("user__username", "email")
    readonly_fields = ("created_at", "last_used_at")


@admin.register(SMSDevice)
class SMSDeviceAdmin(admin.ModelAdmin):
    list_display = ("user", "phone_number", "confirmed", "created_at", "last_used_at")
    list_filter = ("confirmed", "created_at")
    search_fields = ("user__username", "phone_number")
    readonly_fields = ("created_at", "last_used_at")