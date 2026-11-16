from django.utils import timezone
from datetime import timedelta
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated

from .models import User


class BiometricTimeoutView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        """Get current biometric timeout settings and verification status."""
        user = request.user
        now = timezone.now()
        needs_verification = False

        if user.is_biometric_verified and user.last_biometric_verify:
            timeout = timedelta(minutes=user.biometric_timeout_minutes)
            if now - user.last_biometric_verify > timeout:
                needs_verification = True

        return Response({
            "is_biometric_verified": user.is_biometric_verified,
            "biometric_timeout_minutes": user.biometric_timeout_minutes,
            "last_biometric_verify": user.last_biometric_verify.isoformat() if user.last_biometric_verify else None,
            "needs_verification": needs_verification,
        })

    def patch(self, request):
        """Update biometric timeout settings."""
        user = request.user
        timeout_minutes = request.data.get("biometric_timeout_minutes")

        if timeout_minutes is not None:
            try:
                timeout_minutes = int(timeout_minutes)
                if timeout_minutes < 5 or timeout_minutes > 480:  # 5 min to 8 hours
                    return Response({"detail": "Timeout must be between 5 and 480 minutes"}, status=status.HTTP_400_BAD_REQUEST)
                user.biometric_timeout_minutes = timeout_minutes
                user.save(update_fields=["biometric_timeout_minutes"])
            except (ValueError, TypeError):
                return Response({"detail": "Invalid timeout value"}, status=status.HTTP_400_BAD_REQUEST)

        return Response({"detail": "Biometric timeout settings updated"})


class BiometricVerifyView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        """Record a successful biometric verification."""
        user = request.user
        user.last_biometric_verify = timezone.now()
        user.save(update_fields=["last_biometric_verify"])
        return Response({"detail": "Biometric verification recorded"})


def check_biometric_timeout(user):
    """
    Check if user needs biometric re-verification.
    Returns True if verification is needed, False otherwise.
    """
    if not user.is_biometric_verified:
        return False  # User doesn't use biometrics, no check needed

    if not user.last_biometric_verify:
        return True  # Never verified, needs verification

    timeout = timedelta(minutes=user.biometric_timeout_minutes)
    return (timezone.now() - user.last_biometric_verify) > timeout
