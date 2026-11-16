from django.utils import timezone
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from messaging.models import Notification

from .models import NotificationPreference
from .serializers import (
    MarkReadSerializer,
    NotificationPreferenceSerializer,
    NotificationSerializer,
)


class NotificationListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        notifications = Notification.objects.filter(user=request.user).order_by(
            "-created_at", "-id"
        )
        unread = notifications.filter(read_at__isnull=True).count()
        items = notifications[:50]
        return Response({
            "unread": unread,
            "items": NotificationSerializer(items, many=True).data,
        })


class NotificationMarkReadView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = MarkReadSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        notifications = Notification.objects.filter(
            user=request.user,
            read_at__isnull=True,
        )
        ids = serializer.validated_data.get("ids")
        if ids is not None:
            notifications = notifications.filter(id__in=ids)

        updated = notifications.update(read_at=timezone.now())
        unread = Notification.objects.filter(
            user=request.user,
            read_at__isnull=True,
        ).count()
        return Response({"updated": updated, "unread": unread})


class NotificationPreferenceView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        preferences, _ = NotificationPreference.objects.get_or_create(user=request.user)
        return Response(NotificationPreferenceSerializer(preferences).data)

    def patch(self, request):
        preferences, _ = NotificationPreference.objects.get_or_create(user=request.user)
        serializer = NotificationPreferenceSerializer(
            preferences,
            data=request.data,
            partial=True,
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_200_OK)
