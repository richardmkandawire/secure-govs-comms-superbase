from rest_framework.permissions import BasePermission

from .models import Permission, RolePermission, UserPermission, User


def is_fully_verified(user):
    """Check if user is fully verified (email + approval)."""
    return bool(
        user
        and getattr(user, "is_authenticated", False)
        and user.email_verified
        and user.approval_status == User.ApprovalStatus.APPROVED
    )


def has_completed_second_step(user):
    """True when the user has no second-step obligation, or has completed it.

    ``user.is_verified()`` is installed by django-otp's middleware for request
    users; a plain model instance has no such method, so treat it as unverified.
    """
    from .mfa import mfa_required_for

    if not mfa_required_for(user):
        return True
    check = getattr(user, "is_verified", None)
    return bool(callable(check) and check())


class IsAdminRole(BasePermission):
    """Permission class for admin role check."""
    def has_permission(self, request, view):
        user = getattr(request, "user", None)
        return bool(
            user
            and user.is_authenticated
            and user.role == User.Role.ADMIN
            and has_completed_second_step(user)
        )


class IsVerifiedUser(BasePermission):
    """Permission class for verified user check (email, approval, second step)."""
    def has_permission(self, request, view):
        user = getattr(request, "user", None)
        return bool(is_fully_verified(user) and has_completed_second_step(user))


class IsStaffOrAbove(BasePermission):
    """Permission class for staff and above roles."""
    def has_permission(self, request, view):
        user = getattr(request, "user", None)
        if not user or not user.is_authenticated:
            return False
        return bool(
            user.role in [User.Role.ADMIN, User.Role.DEPT_HEAD, User.Role.STAFF]
            and has_completed_second_step(user)
        )


def has_permission(user, module, action):
    """
    Check if a user has a specific permission.
    Returns True if user has the permission directly or through their role.
    """
    if user.is_superuser:
        return True

    # Check direct user permissions (explicit grants/revokes)
    try:
        user_perm = UserPermission.objects.get(
            user=user,
            permission__module=module,
            permission__action=action
        )
        return user_perm.granted
    except UserPermission.DoesNotExist:
        pass

    # Check role-based permissions
    try:
        RolePermission.objects.get(
            role=user.role,
            permission__module=module,
            permission__action=action
        )
        return True
    except RolePermission.DoesNotExist:
        return False


def grant_permission_to_role(role, module, action, granted_by=None):
    """Grant a permission to a role."""
    permission, _ = Permission.objects.get_or_create(
        module=module,
        action=action,
        defaults={"name": f"{module}.{action}"}
    )
    role_perm, created = RolePermission.objects.get_or_create(
        role=role,
        permission=permission,
        defaults={"granted_by": granted_by}
    )
    return role_perm


def grant_permission_to_user(user, module, action, granted=True, granted_by=None):
    """Grant or revoke a permission for a specific user."""
    permission, _ = Permission.objects.get_or_create(
        module=module,
        action=action,
        defaults={"name": f"{module}.{action}"}
    )
    user_perm, created = UserPermission.objects.get_or_create(
        user=user,
        permission=permission,
        defaults={"granted": granted, "granted_by": granted_by}
    )
    if not created:
        user_perm.granted = granted
        user_perm.granted_by = granted_by
        user_perm.save()
    return user_perm


def get_user_permissions(user):
    """Get all permissions for a user (including role permissions)."""
    if user.is_superuser:
        return Permission.objects.all()

    direct_perms = UserPermission.objects.filter(user=user, granted=True).select_related('permission')
    role_perms = RolePermission.objects.filter(role=user.role).select_related('permission')

    permission_ids = set()
    for dp in direct_perms:
        permission_ids.add(dp.permission.id)
    for rp in role_perms:
        permission_ids.add(rp.permission.id)

    return Permission.objects.filter(id__in=permission_ids)


METHOD_ACTIONS = {
    "GET": "view",
    "HEAD": "view",
    "OPTIONS": "view",
    "POST": "create",
    "PUT": "edit",
    "PATCH": "edit",
    "DELETE": "delete",
}


class ModulePermission(BasePermission):
    """Enforce a module-level RBAC grant, picking the action from the HTTP method.

    ``view.rbac_action`` can override the method-derived action for a single
    view class (e.g. a POST endpoint that is an edit rather than a create).
    """

    module = None
    message = "You do not have permission to perform this action."

    def has_permission(self, request, view):
        user = getattr(request, "user", None)
        if not user or not user.is_authenticated:
            return False
        if not has_completed_second_step(user):
            return False
        action = getattr(view, "rbac_action", None) or METHOD_ACTIONS.get(request.method, "view")
        return has_permission(user, self.module, action)


def module_permission(module):
    """Build a DRF permission class enforcing ``module`` permissions by HTTP method."""
    return type(f"ModulePermission_{module}", (ModulePermission,), {"module": module})
