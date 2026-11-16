from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated

from .models import User


class SensitiveActionMFAView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        """Check if user requires MFA for sensitive actions."""
        user = request.user
        return Response({
            "require_mfa": user.require_mfa_for_sensitive_actions,
            "has_mfa_enabled": user.mfa.exists() if hasattr(user, 'mfa') else False,
        })

    def patch(self, request):
        """Toggle MFA requirement for sensitive actions."""
        user = request.user
        require_mfa = request.data.get("require_mfa")

        if require_mfa is not None:
            user.require_mfa_for_sensitive_actions = bool(require_mfa)
            user.save(update_fields=["require_mfa_for_sensitive_actions"])

        return Response({"detail": "MFA requirement updated"})


def check_sensitive_action_requirement(user):
    """
    Check if a sensitive action requires MFA verification.
    Returns True if MFA is required and user has it enabled.
    """
    if not user.require_mfa_for_sensitive_actions:
        return False

    # Check if user has MFA enabled
    if hasattr(user, 'mfa') and user.mfa.exists():
        return True

    return False


SENSITIVE_ACTIONS = {
    "delete_message",
    "forward_message",
    "revoke_session",
    "delete_organization_member",
    "update_permissions",
    "change_password_policy",
    "modify_ip_whitelist",
}
