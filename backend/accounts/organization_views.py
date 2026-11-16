from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from django.db.models import Count
from django.utils import timezone

from accounts.permissions import IsAdminRole
from audit.utils import log_event
from .models import Organization, OrganizationMember, User


class OrganizationListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        """List organizations the user is a member of."""
        memberships = OrganizationMember.objects.filter(
            user=request.user,
            status=OrganizationMember.MemberStatus.ACTIVE
        ).select_related("organization")

        data = [{
            "id": m.organization.id,
            "name": m.organization.name,
            "slug": m.organization.slug,
            "plan": m.organization.plan,
            "status": m.organization.status,
            "role": m.role,
            "max_users": m.organization.max_users,
            "max_storage_gb": m.organization.max_storage_gb,
            "description": m.organization.description,
            "mfa_enforced": m.organization.mfa_enforced,
            "mfa_required_roles": m.organization.mfa_required_roles or [],
            "mfa_grace_days": m.organization.mfa_grace_days,
            "mfa_grace_started_at": m.organization.mfa_grace_started_at.isoformat() if m.organization.mfa_grace_started_at else None,
            "member_count": OrganizationMember.objects.filter(
                organization=m.organization,
                status=OrganizationMember.MemberStatus.ACTIVE
            ).count(),
        } for m in memberships]

        return Response(data)

    def post(self, request):
        """Create a new organization."""
        name = request.data.get("name")
        slug = request.data.get("slug")
        description = request.data.get("description", "")

        if not name or not slug:
            return Response({"detail": "name and slug are required"}, status=status.HTTP_400_BAD_REQUEST)

        # Check if slug is unique
        if Organization.objects.filter(slug=slug).exists():
            return Response({"detail": "Slug already exists"}, status=status.HTTP_400_BAD_REQUEST)

        org = Organization.objects.create(
            name=name,
            slug=slug,
            description=description,
            status=Organization.Status.ACTIVE
        )

        # Make the creator the owner
        OrganizationMember.objects.create(
            organization=org,
            user=request.user,
            role=OrganizationMember.OrgRole.OWNER,
            status=OrganizationMember.MemberStatus.ACTIVE
        )

        return Response({
            "id": org.id,
            "name": org.name,
            "slug": org.slug,
            "plan": org.plan,
            "status": org.status,
        }, status=status.HTTP_201_CREATED)


class OrganizationDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, org_id):
        """Get organization details."""
        try:
            membership = OrganizationMember.objects.get(
                organization_id=org_id,
                user=request.user,
                status=OrganizationMember.MemberStatus.ACTIVE
            )
        except OrganizationMember.DoesNotExist:
            return Response({"detail": "Not a member of this organization"}, status=status.HTTP_403_FORBIDDEN)

        org = membership.organization
        members = OrganizationMember.objects.filter(
            organization=org,
            status=OrganizationMember.MemberStatus.ACTIVE
        ).select_related("user")

        return Response({
            "id": org.id,
            "name": org.name,
            "slug": org.slug,
            "plan": org.plan,
            "status": org.status,
            "max_users": org.max_users,
            "max_storage_gb": org.max_storage_gb,
            "logo_url": org.logo_url,
            "description": org.description,
            "mfa_enforced": org.mfa_enforced,
            "mfa_required_roles": org.mfa_required_roles or [],
            "mfa_grace_days": org.mfa_grace_days,
            "mfa_grace_started_at": org.mfa_grace_started_at.isoformat() if org.mfa_grace_started_at else None,
            "your_role": membership.role,
            "created_at": org.created_at.isoformat(),
            "updated_at": org.updated_at.isoformat(),
            "members": [{
                "id": m.id,
                "user": m.user.username,
                "role": m.role,
                "joined_at": m.joined_at.isoformat(),
            } for m in members],
        })

    def patch(self, request, org_id):
        """Update organization (owner/admin only)."""
        try:
            membership = OrganizationMember.objects.get(
                organization_id=org_id,
                user=request.user,
                status=OrganizationMember.MemberStatus.ACTIVE
            )
        except OrganizationMember.DoesNotExist:
            return Response({"detail": "Not a member of this organization"}, status=status.HTTP_403_FORBIDDEN)

        if membership.role not in [OrganizationMember.OrgRole.OWNER, OrganizationMember.OrgRole.ADMIN]:
            return Response({"detail": "Insufficient permissions"}, status=status.HTTP_403_FORBIDDEN)

        org = membership.organization
        if "name" in request.data:
            org.name = request.data["name"]
        if "description" in request.data:
            org.description = request.data["description"]
        if "logo_url" in request.data:
            org.logo_url = request.data["logo_url"]

        policy_changed = False
        if "mfa_required_roles" in request.data:
            roles = request.data["mfa_required_roles"] or []
            if not isinstance(roles, (list, tuple)):
                return Response({"detail": "mfa_required_roles must be a list"}, status=status.HTTP_400_BAD_REQUEST)
            org.mfa_required_roles = [r for r in roles if r in User.Role.values]
            policy_changed = True
        if "mfa_grace_days" in request.data:
            try:
                grace_days = int(request.data["mfa_grace_days"])
            except (ValueError, TypeError):
                return Response({"detail": "Invalid grace days value"}, status=status.HTTP_400_BAD_REQUEST)
            if grace_days < 0:
                return Response({"detail": "Grace days cannot be negative"}, status=status.HTTP_400_BAD_REQUEST)
            org.mfa_grace_days = grace_days
            policy_changed = True
        if "mfa_enforced" in request.data:
            org.mfa_enforced = bool(request.data["mfa_enforced"])
            if org.mfa_enforced and not org.mfa_grace_started_at:
                org.mfa_grace_started_at = timezone.now()
            policy_changed = True

        org.save()

        if policy_changed:
            log_event(
                request, "mfa_policy_updated", user=request.user,
                mfa_enforced=org.mfa_enforced, roles=org.mfa_required_roles,
            )

        return Response({"detail": "Organization updated"})


class OrganizationMemberListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, org_id):
        """List organization members."""
        try:
            membership = OrganizationMember.objects.get(
                organization_id=org_id,
                user=request.user,
                status=OrganizationMember.MemberStatus.ACTIVE
            )
        except OrganizationMember.DoesNotExist:
            return Response({"detail": "Not a member of this organization"}, status=status.HTTP_403_FORBIDDEN)

        members = OrganizationMember.objects.filter(
            organization_id=org_id
        ).select_related("user")

        data = [{
            "id": m.id,
            "user": m.user.username,
            "user_email": m.user.email,
            "role": m.role,
            "status": m.status,
            "joined_at": m.joined_at.isoformat(),
            "invited_by": m.invited_by.username if m.invited_by else None,
        } for m in members]

        return Response(data)

    def post(self, request, org_id):
        """Invite a user to the organization (owner/admin only)."""
        try:
            membership = OrganizationMember.objects.get(
                organization_id=org_id,
                user=request.user,
                status=OrganizationMember.MemberStatus.ACTIVE
            )
        except OrganizationMember.DoesNotExist:
            return Response({"detail": "Not a member of this organization"}, status=status.HTTP_403_FORBIDDEN)

        if membership.role not in [OrganizationMember.OrgRole.OWNER, OrganizationMember.OrgRole.ADMIN]:
            return Response({"detail": "Insufficient permissions"}, status=status.HTTP_403_FORBIDDEN)

        username = request.data.get("username")
        role = request.data.get("role", OrganizationMember.OrgRole.MEMBER)

        if not username:
            return Response({"detail": "username is required"}, status=status.HTTP_400_BAD_REQUEST)

        try:
            user = User.objects.get(username=username)
        except User.DoesNotExist:
            return Response({"detail": "User not found"}, status=status.HTTP_404_NOT_FOUND)

        # Check if already a member
        if OrganizationMember.objects.filter(organization_id=org_id, user=user).exists():
            return Response({"detail": "User is already a member"}, status=status.HTTP_400_BAD_REQUEST)

        # Check organization limit
        org = membership.organization
        current_count = OrganizationMember.objects.filter(
            organization=org,
            status=OrganizationMember.MemberStatus.ACTIVE
        ).count()
        if current_count >= org.max_users:
            return Response({"detail": "Organization user limit reached"}, status=status.HTTP_400_BAD_REQUEST)

        OrganizationMember.objects.create(
            organization_id=org_id,
            user=user,
            role=role,
            status=OrganizationMember.MemberStatus.INVITED,
            invited_by=request.user
        )

        return Response({"detail": "User invited to organization"}, status=status.HTTP_201_CREATED)


class OrganizationMemberDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def patch(self, request, org_id, member_id):
        """Update member role or status (owner/admin only)."""
        try:
            membership = OrganizationMember.objects.get(
                organization_id=org_id,
                user=request.user,
                status=OrganizationMember.MemberStatus.ACTIVE
            )
        except OrganizationMember.DoesNotExist:
            return Response({"detail": "Not a member of this organization"}, status=status.HTTP_403_FORBIDDEN)

        if membership.role not in [OrganizationMember.OrgRole.OWNER, OrganizationMember.OrgRole.ADMIN]:
            return Response({"detail": "Insufficient permissions"}, status=status.HTTP_403_FORBIDDEN)

        try:
            target_member = OrganizationMember.objects.get(id=member_id, organization_id=org_id)
        except OrganizationMember.DoesNotExist:
            return Response({"detail": "Member not found"}, status=status.HTTP_404_NOT_FOUND)

        # Cannot demote the owner
        if target_member.role == OrganizationMember.OrgRole.OWNER and "role" in request.data:
            return Response({"detail": "Cannot change owner role"}, status=status.HTTP_400_BAD_REQUEST)

        if "role" in request.data:
            target_member.role = request.data["role"]
        if "status" in request.data:
            target_member.status = request.data["status"]
        target_member.save()

        return Response({"detail": "Member updated"})

    def delete(self, request, org_id, member_id):
        """Remove member from organization (owner/admin only)."""
        try:
            membership = OrganizationMember.objects.get(
                organization_id=org_id,
                user=request.user,
                status=OrganizationMember.MemberStatus.ACTIVE
            )
        except OrganizationMember.DoesNotExist:
            return Response({"detail": "Not a member of this organization"}, status=status.HTTP_403_FORBIDDEN)

        if membership.role not in [OrganizationMember.OrgRole.OWNER, OrganizationMember.OrgRole.ADMIN]:
            return Response({"detail": "Insufficient permissions"}, status=status.HTTP_403_FORBIDDEN)

        try:
            target_member = OrganizationMember.objects.get(id=member_id, organization_id=org_id)
        except OrganizationMember.DoesNotExist:
            return Response({"detail": "Member not found"}, status=status.HTTP_404_NOT_FOUND)

        # Cannot remove the owner
        if target_member.role == OrganizationMember.OrgRole.OWNER:
            return Response({"detail": "Cannot remove owner"}, status=status.HTTP_400_BAD_REQUEST)

        target_member.status = OrganizationMember.MemberStatus.REMOVED
        target_member.save()

        return Response({"detail": "Member removed"})
