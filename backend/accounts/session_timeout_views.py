from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated

from accounts.permissions import IsAdminRole
from .models import User, Organization


class SessionTimeoutView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        """Get session timeout settings for the user."""
        user = request.user

        if user.organization:
            settings = {
                "session_timeout_minutes": user.organization.session_timeout_minutes,
                "enable_idle_timeout": user.organization.enable_idle_timeout,
                "idle_timeout_minutes": user.organization.idle_timeout_minutes,
                "source": "organization",
            }
        else:
            # Default global settings
            settings = {
                "session_timeout_minutes": 60,
                "enable_idle_timeout": True,
                "idle_timeout_minutes": 30,
                "source": "global",
            }

        return Response(settings)


class OrganizationSessionTimeoutView(APIView):
    permission_classes = [IsAuthenticated, IsAdminRole]

    def patch(self, request, org_id):
        """Update session timeout settings for an organization."""
        try:
            organization = Organization.objects.get(id=org_id)
        except Organization.DoesNotExist:
            return Response({"detail": "Organization not found"}, status=status.HTTP_404_NOT_FOUND)

        session_timeout = request.data.get("session_timeout_minutes")
        enable_idle = request.data.get("enable_idle_timeout")
        idle_timeout = request.data.get("idle_timeout_minutes")

        if session_timeout is not None:
            try:
                session_timeout = int(session_timeout)
                if session_timeout < 5 or session_timeout > 1440:  # 5 min to 24 hours
                    return Response({"detail": "Session timeout must be between 5 and 1440 minutes"}, status=status.HTTP_400_BAD_REQUEST)
                organization.session_timeout_minutes = session_timeout
            except (ValueError, TypeError):
                return Response({"detail": "Invalid session timeout value"}, status=status.HTTP_400_BAD_REQUEST)

        if enable_idle is not None:
            organization.enable_idle_timeout = bool(enable_idle)

        if idle_timeout is not None:
            try:
                idle_timeout = int(idle_timeout)
                if idle_timeout < 5 or idle_timeout > 480:  # 5 min to 8 hours
                    return Response({"detail": "Idle timeout must be between 5 and 480 minutes"}, status=status.HTTP_400_BAD_REQUEST)
                organization.idle_timeout_minutes = idle_timeout
            except (ValueError, TypeError):
                return Response({"detail": "Invalid idle timeout value"}, status=status.HTTP_400_BAD_REQUEST)

        organization.save()
        return Response({"detail": "Session timeout settings updated"})
