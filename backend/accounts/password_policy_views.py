from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated

from .models import User, Organization
from .password_policy import validate_password_policy, check_password_rotation, check_password_in_history


class PasswordPolicyView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        """Get current password policy settings."""
        user = request.user

        if user.organization:
            policy = {
                "min_length": user.organization.password_min_length,
                "require_uppercase": user.organization.password_require_uppercase,
                "require_lowercase": user.organization.password_require_lowercase,
                "require_digit": user.organization.password_require_digit,
                "require_special": user.organization.password_require_special,
                "rotation_days": user.organization.password_rotation_days,
                "history_count": user.organization.password_history_count,
                "source": "organization",
            }
        else:
            # Default global policy
            policy = {
                "min_length": 8,
                "require_uppercase": True,
                "require_lowercase": True,
                "require_digit": True,
                "require_special": True,
                "rotation_days": 90,
                "history_count": 5,
                "source": "global",
            }

        # Check if password rotation is needed
        needs_rotation = check_password_rotation(user)

        return Response({
            "policy": policy,
            "needs_rotation": needs_rotation,
        })

    def post(self, request):
        """Validate a proposed password against the policy."""
        password = request.data.get("password")

        if not password:
            return Response({"detail": "password is required"}, status=status.HTTP_400_BAD_REQUEST)

        is_valid, error = validate_password_policy(password, request.user)

        if is_valid:
            return Response({"valid": True})
        else:
            return Response({"valid": False, "error": error}, status=status.HTTP_400_BAD_REQUEST)


class PasswordRotationCheckView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        """Check if user's password needs rotation."""
        needs_rotation = check_password_rotation(request.user)
        return Response({"needs_rotation": needs_rotation})
