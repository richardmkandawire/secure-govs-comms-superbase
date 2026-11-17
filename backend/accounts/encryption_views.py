from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated

from audit.utils import log_event
from .models import EncryptionKey


class EncryptionKeyListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        """Get this user's active public encryption keys for their devices."""
        keys = EncryptionKey.objects.filter(
            user=request.user,
            key_type=EncryptionKey.KeyType.RSA_PUBLIC,
            is_active=True,
        )
        data = [{
            "id": k.id,
            "key_type": k.key_type,
            "key_id": k.key_id,
            "key_data": k.key_data,
            "created_at": k.created_at.isoformat(),
        } for k in keys]
        return Response(data)

    def post(self, request):
        """Upload a new encryption key (public key)."""
        key_type = request.data.get("key_type")
        key_data = request.data.get("key_data")
        key_id = request.data.get("key_id")

        if not all([key_type, key_data, key_id]):
            return Response({"detail": "key_type, key_data, and key_id are required"}, status=status.HTTP_400_BAD_REQUEST)

        if key_type != EncryptionKey.KeyType.RSA_PUBLIC:
            return Response(
                {"detail": "Only public encryption keys can be registered."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # Check if key_id already exists
        if EncryptionKey.objects.filter(key_id=key_id).exists():
            return Response({"detail": "Key ID already exists"}, status=status.HTTP_400_BAD_REQUEST)

        EncryptionKey.objects.create(
            user=request.user,
            key_type=key_type,
            key_data=key_data,
            key_id=key_id
        )

        return Response({"detail": "Encryption key registered"}, status=status.HTTP_201_CREATED)


class EncryptionKeyRevokeView(APIView):
    permission_classes = [IsAuthenticated]

    def delete(self, request, key_id):
        key = EncryptionKey.objects.filter(
            user=request.user,
            key_type=EncryptionKey.KeyType.RSA_PUBLIC,
            key_id=key_id,
            is_active=True,
        ).first()
        if key is None:
            return Response({"detail": "Active encryption device not found."}, status=status.HTTP_404_NOT_FOUND)

        key.is_active = False
        key.save(update_fields=["is_active"])
        log_event(request, "encryption_device_revoked", user=request.user, key_id=key_id)
        return Response({"detail": "Encryption device revoked. It cannot decrypt messages sent after revocation."})


class UserPublicKeyView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, user_id):
        """Get a user's public encryption key."""
        if str(request.user.id) == str(user_id):
            return Response({"detail": "Cannot retrieve your own key via this endpoint"}, status=status.HTTP_400_BAD_REQUEST)

        keys = list(EncryptionKey.objects.filter(
            user_id=user_id,
            key_type=EncryptionKey.KeyType.RSA_PUBLIC,
            is_active=True,
        ).order_by("created_at"))
        if not keys:
            return Response({"detail": "User has no public key registered"}, status=status.HTTP_404_NOT_FOUND)
        key = keys[-1]
        return Response({
            "user_id": key.user.id,
            "username": key.user.username,
            "key_type": key.key_type,
            "key_id": key.key_id,
            "key_data": key.key_data,
            "keys": [{"key_id": item.key_id, "key_data": item.key_data} for item in keys],
        })
