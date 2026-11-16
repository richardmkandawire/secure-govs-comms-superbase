from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.serializers import Serializer, CharField, BooleanField

from .models import Permission, RolePermission, UserPermission
from .permissions import has_permission, grant_permission_to_role, grant_permission_to_user, get_user_permissions


class PermissionSerializer(Serializer):
    module = CharField()
    action = CharField()
    name = CharField()
    description = CharField(allow_blank=True, required=False)


class RolePermissionSerializer(Serializer):
    role = CharField()
    permission = PermissionSerializer()
    granted_at = CharField(read_only=True)


class UserPermissionSerializer(Serializer):
    user = CharField()
    permission = PermissionSerializer()
    granted = BooleanField()
    granted_at = CharField(read_only=True)


class PermissionListView(APIView):
    def get(self, request):
        """List all available permissions."""
        if not has_permission(request.user, "users", "view"):
            return Response({"detail": "Permission denied"}, status=status.HTTP_403_FORBIDDEN)

        permissions = Permission.objects.all()
        data = [{
            "id": p.id,
            "name": p.name,
            "module": p.module,
            "action": p.action,
            "description": p.description
        } for p in permissions]
        return Response(data)


class RolePermissionListView(APIView):
    def get(self, request):
        """List all role permissions."""
        if not has_permission(request.user, "users", "view"):
            return Response({"detail": "Permission denied"}, status=status.HTTP_403_FORBIDDEN)

        role_perms = RolePermission.objects.select_related("permission", "granted_by").all()
        data = [{
            "id": rp.id,
            "role": rp.role,
            "permission": {
                "id": rp.permission.id,
                "name": rp.permission.name,
                "module": rp.permission.module,
                "action": rp.permission.action
            },
            "granted_at": rp.granted_at.isoformat() if rp.granted_at else None,
            "granted_by": rp.granted_by.username if rp.granted_by else None
        } for rp in role_perms]
        return Response(data)

    def post(self, request):
        """Grant a permission to a role."""
        if not has_permission(request.user, "users", "admin"):
            return Response({"detail": "Permission denied"}, status=status.HTTP_403_FORBIDDEN)

        role = request.data.get("role")
        module = request.data.get("module")
        action = request.data.get("action")

        if not all([role, module, action]):
            return Response({"detail": "role, module, and action are required"}, status=status.HTTP_400_BAD_REQUEST)

        role_perm = grant_permission_to_role(role, module, action, granted_by=request.user)
        return Response({"detail": "Permission granted to role"}, status=status.HTTP_201_CREATED)

    def delete(self, request):
        """Revoke a permission from a role."""
        if not has_permission(request.user, "users", "admin"):
            return Response({"detail": "Permission denied"}, status=status.HTTP_403_FORBIDDEN)

        role = request.query_params.get("role") or request.data.get("role")
        module = request.query_params.get("module") or request.data.get("module")
        action = request.query_params.get("action") or request.data.get("action")

        if not all([role, module, action]):
            return Response({"detail": "role, module, and action are required"}, status=status.HTTP_400_BAD_REQUEST)

        deleted, _ = RolePermission.objects.filter(
            role=role, permission__module=module, permission__action=action
        ).delete()
        if not deleted:
            return Response({"detail": "That grant does not exist"}, status=status.HTTP_404_NOT_FOUND)
        return Response({"detail": "Permission revoked from role"})


class UserPermissionListView(APIView):
    def get(self, request):
        """List permissions for a specific user or all users."""
        if not has_permission(request.user, "users", "view"):
            return Response({"detail": "Permission denied"}, status=status.HTTP_403_FORBIDDEN)

        user_id = request.query_params.get("user_id")
        if user_id:
            user_perms = UserPermission.objects.filter(user_id=user_id).select_related("permission", "user", "granted_by")
        else:
            user_perms = UserPermission.objects.select_related("permission", "user", "granted_by").all()

        data = [{
            "id": up.id,
            "user": up.user.username,
            "permission": {
                "id": up.permission.id,
                "name": up.permission.name,
                "module": up.permission.module,
                "action": up.permission.action
            },
            "granted": up.granted,
            "granted_at": up.granted_at.isoformat() if up.granted_at else None,
            "granted_by": up.granted_by.username if up.granted_by else None
        } for up in user_perms]
        return Response(data)

    def post(self, request):
        """Grant or revoke a permission for a user."""
        if not has_permission(request.user, "users", "admin"):
            return Response({"detail": "Permission denied"}, status=status.HTTP_403_FORBIDDEN)

        user_id = request.data.get("user_id")
        module = request.data.get("module")
        action = request.data.get("action")
        granted = request.data.get("granted", True)

        if not all([user_id, module, action]):
            return Response({"detail": "user_id, module, and action are required"}, status=status.HTTP_400_BAD_REQUEST)

        from .models import User
        try:
            user = User.objects.get(id=user_id)
        except User.DoesNotExist:
            return Response({"detail": "User not found"}, status=status.HTTP_404_NOT_FOUND)

        user_perm = grant_permission_to_user(user, module, action, granted=granted, granted_by=request.user)
        return Response({"detail": "Permission updated for user"}, status=status.HTTP_201_CREATED)


class MyPermissionsView(APIView):
    def get(self, request):
        """Get current user's permissions."""
        permissions = get_user_permissions(request.user)
        data = [{
            "id": p.id,
            "name": p.name,
            "module": p.module,
            "action": p.action,
            "description": p.description
        } for p in permissions]
        return Response(data)
