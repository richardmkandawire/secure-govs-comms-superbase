import ipaddress
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated

from accounts.permissions import IsAdminRole
from .models import IPWhitelist, Organization


class IPWhitelistListView(APIView):
    permission_classes = [IsAuthenticated, IsAdminRole]

    def get(self, request):
        """List all IP whitelist entries."""
        whitelist_type = request.query_params.get("type", "global")
        org_id = request.query_params.get("org_id")

        whitelist = IPWhitelist.objects.all()

        if whitelist_type == "organization" and org_id:
            whitelist = whitelist.filter(whitelist_type=IPWhitelist.WhitelistType.ORGANIZATION, organization_id=org_id)
        elif whitelist_type == "global":
            whitelist = whitelist.filter(whitelist_type=IPWhitelist.WhitelistType.GLOBAL)

        data = [{
            "id": w.id,
            "whitelist_type": w.whitelist_type,
            "organization": w.organization.name if w.organization else None,
            "ip_address": str(w.ip_address),
            "cidr": w.cidr,
            "description": w.description,
            "created_at": w.created_at.isoformat(),
            "created_by": w.created_by.username if w.created_by else None,
        } for w in whitelist]

        return Response(data)

    def post(self, request):
        """Add a new IP whitelist entry."""
        whitelist_type = request.data.get("whitelist_type", "global")
        org_id = request.data.get("organization_id")
        ip_address = request.data.get("ip_address")
        cidr = request.data.get("cidr", 32)
        description = request.data.get("description", "")

        if not ip_address:
            return Response({"detail": "ip_address is required"}, status=status.HTTP_400_BAD_REQUEST)

        # Validate CIDR range
        try:
            network = ipaddress.ip_network(f"{ip_address}/{cidr}", strict=False)
        except ValueError as e:
            return Response({"detail": f"Invalid IP/CIDR: {str(e)}"}, status=status.HTTP_400_BAD_REQUEST)

        # Create whitelist entry
        organization = None
        if whitelist_type == "organization" and org_id:
            try:
                organization = Organization.objects.get(id=org_id)
            except Organization.DoesNotExist:
                return Response({"detail": "Organization not found"}, status=status.HTTP_404_NOT_FOUND)

        IPWhitelist.objects.create(
            whitelist_type=whitelist_type,
            organization=organization,
            ip_address=str(network.network_address),
            cidr=network.prefixlen,
            description=description,
            created_by=request.user
        )

        return Response({"detail": "IP whitelist entry added"}, status=status.HTTP_201_CREATED)


class IPWhitelistDetailView(APIView):
    permission_classes = [IsAuthenticated, IsAdminRole]

    def delete(self, request, whitelist_id):
        """Remove an IP whitelist entry."""
        try:
            whitelist = IPWhitelist.objects.get(id=whitelist_id)
        except IPWhitelist.DoesNotExist:
            return Response({"detail": "Whitelist entry not found"}, status=status.HTTP_404_NOT_FOUND)

        whitelist.delete()
        return Response({"detail": "IP whitelist entry removed"})


def is_ip_allowed(ip_address, user=None):
    """
    Check if an IP address is allowed based on whitelist rules.
    Returns True if allowed, False otherwise.
    """
    ip = ipaddress.ip_address(ip_address)

    # Check global whitelist
    global_whitelists = IPWhitelist.objects.filter(whitelist_type=IPWhitelist.WhitelistType.GLOBAL)
    if global_whitelists.exists():
        for whitelist in global_whitelists:
            network = ipaddress.ip_network(f"{whitelist.ip_address}/{whitelist.cidr}", strict=False)
            if ip in network:
                return True
        # If global whitelist exists and IP not in it, deny
        return False

    # Check organization whitelist if user has organization
    if user and user.organization:
        org_whitelists = IPWhitelist.objects.filter(
            whitelist_type=IPWhitelist.WhitelistType.ORGANIZATION,
            organization=user.organization
        )
        if org_whitelists.exists():
            for whitelist in org_whitelists:
                network = ipaddress.ip_network(f"{whitelist.ip_address}/{whitelist.cidr}", strict=False)
                if ip in network:
                    return True
            # If org whitelist exists and IP not in it, deny
            return False

    # No whitelist restrictions, allow by default
    return True
