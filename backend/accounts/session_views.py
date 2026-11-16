from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated

from accounts.permissions import IsAdminRole
from .models import UserSession


class SessionListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        """Get current user's active sessions."""
        sessions = UserSession.objects.filter(
            user=request.user,
            is_active=True
        ).order_by("-last_activity")

        data = [{
            "id": s.id,
            "device_name": s.device_name,
            "device_type": s.device_type,
            "ip_address": str(s.ip_address),
            "location": s.location,
            "last_activity": s.last_activity.isoformat(),
            "created_at": s.created_at.isoformat(),
        } for s in sessions]

        return Response(data)


class SessionRevokeView(APIView):
    permission_classes = [IsAuthenticated]

    def delete(self, request, session_id):
        """Revoke a specific session."""
        try:
            session = UserSession.objects.get(id=session_id, user=request.user)
        except UserSession.DoesNotExist:
            return Response({"detail": "Session not found"}, status=status.HTTP_404_NOT_FOUND)

        session.is_active = False
        session.save()

        return Response({"detail": "Session revoked"})


class SessionRevokeAllView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        """Revoke all sessions except current."""
        current_session_key = request.session.session_key
        count = UserSession.objects.filter(
            user=request.user,
            is_active=True
        ).exclude(session_key=current_session_key).update(is_active=False)

        return Response({"detail": f"Revoked {count} session(s)"})


class AllSessionsView(APIView):
    permission_classes = [IsAuthenticated, IsAdminRole]

    def get(self, request):
        """Admin view to see all user sessions."""
        user_id = request.query_params.get("user_id")
        limit = int(request.query_params.get("limit", 100))

        sessions = UserSession.objects.select_related("user")

        if user_id:
            sessions = sessions.filter(user_id=user_id)

        sessions = sessions.order_by("-last_activity")[:limit]

        data = [{
            "id": s.id,
            "user": s.user.username,
            "device_name": s.device_name,
            "device_type": s.device_type,
            "ip_address": str(s.ip_address),
            "location": s.location,
            "is_active": s.is_active,
            "last_activity": s.last_activity.isoformat(),
            "created_at": s.created_at.isoformat(),
        } for s in sessions]

        return Response(data)
