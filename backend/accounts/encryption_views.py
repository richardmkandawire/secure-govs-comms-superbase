from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated

from .models import EncryptionKey


class EncryptionKeyListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        """Get current user's encryption keys."""
        keys = EncryptionKey.objects.filter(user=request.user, is_active=True)
        data = [{
            "id": k.id,
            "key_type": k.key_type,
            "key_id": k.key_id,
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

        if key_type not in [choice[0] for choice in EncryptionKey.KeyType.choices]:
            return Response({"detail": "Invalid key_type"}, status=status.HTTP_400_BAD_REQUEST)

        # Check if key_id already exists
        if EncryptionKey.objects.filter(key_id=key_id).exists():
            return Response({"detail": "Key ID already exists"}, status=status.HTTP_400_BAD_REQUEST)

        # Deactivate old keys of same type
        EncryptionKey.objects.filter(
            user=request.user,
            key_type=key_type,
            is_active=True
        ).update(is_active=False)

        # Create new key
        EncryptionKey.objects.create(
            user=request.user,
            key_type=key_type,
            key_data=key_data,
            key_id=key_id
        )

        return Response({"detail": "Encryption key registered"}, status=status.HTTP_201_CREATED)


class UserPublicKeyView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, user_id):
        """Get a user's public encryption key."""
        if str(request.user.id) == str(user_id):
            return Response({"detail": "Cannot retrieve your own key via this endpoint"}, status=status.HTTP_400_BAD_REQUEST)

        try:
            key = EncryptionKey.objects.get(
                user_id=user_id,
                key_type=EncryptionKey.KeyType.RSA_PUBLIC,
                is_active=True
            )
        except EncryptionKey.DoesNotExist:
            return Response({"detail": "User has no public key registered"}, status=status.HTTP_404_NOT_FOUND)

        return Response({
            "user_id": key.user.id,
            "username": key.user.username,
            "key_type": key.key_type,
            "key_id": key.key_id,
            "key_data": key.key_data,
        })
