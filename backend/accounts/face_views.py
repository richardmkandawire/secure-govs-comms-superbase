from datetime import timedelta

from django.db import transaction
from django.utils import timezone
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_protect
from django_otp.plugins.otp_static.models import StaticDevice
from rest_framework import status
from rest_framework.authentication import SessionAuthentication
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from audit.models import AuditLog
from audit.utils import log_event
from . import face
from .mfa import has_mfa_method, mark_user_verified
from .face import FaceError
from .mfa import format_backup_code, generate_backup_codes
from .mfa_views import MfaBaseView, no_store
from .models import FaceTemplate, User
from .permissions import is_fully_verified

ENROLL_SESSION_KEY = "face_enroll_user_id"  # set at registration, before approval
MAX_FAILURES, FAILURE_WINDOW = 5, timedelta(minutes=15)
FACE_FAILED = {"detail": "Face check failed. Try again, or use another sign-in method."}


def resolve_actor(request):
    """(user, is_registrant). A signed-in user, or a person who just registered in this
    browser session and is waiting for approval."""
    u = request.user
    if u.is_authenticated:
        return u, False
    uid = request.session.get(ENROLL_SESSION_KEY)
    if uid:
        user = User.objects.filter(pk=uid, approval_status=User.ApprovalStatus.PENDING).first()
        if user:
            return user, True
    return None, False


class FaceBaseView(MfaBaseView):
    authentication_classes = [SessionAuthentication]
    permission_classes = [AllowAny]

    @method_decorator(csrf_protect)
    def dispatch(self, *args, **kwargs):
        return super().dispatch(*args, **kwargs)


class FaceChallengeView(FaceBaseView):
    """Gives the browser a random prompt ("turn your head to your left")."""

    def post(self, request):
        actor, _ = resolve_actor(request)
        if actor is None:
            return Response({"detail": "Not allowed."}, status=status.HTTP_403_FORBIDDEN)
        direction = face.new_challenge(request.session)
        return Response(
            {
                "direction": direction,
                "prompt": f"Look straight at the camera, then turn your head to your {direction}.",
                "min_frames": face.MIN_FRAMES,
                "max_frames": face.MAX_FRAMES,
            }
        )


class FaceEnrollView(FaceBaseView):
    def post(self, request):
        actor, is_registrant = resolve_actor(request)
        if actor is None:
            return Response({"detail": "Not allowed."}, status=status.HTTP_403_FORBIDDEN)
        if not is_registrant and has_mfa_method(actor) and not is_fully_verified(actor):
            return Response(
                {"detail": "Complete your sign-in first."}, status=status.HTTP_403_FORBIDDEN
            )
        if FaceTemplate.objects.filter(user=actor).exists():
            return Response(
                {"detail": "Face already enrolled. Ask an administrator to reset it."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        if request.data.get("consent") is not True:
            return Response(
                {"detail": "You must agree to the face data notice to continue."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        direction = face.pop_challenge(request.session)
        if direction is None:
            return Response(
                {"detail": "The prompt expired. Please start again."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        try:
            frames = face.decode_frames(request.data.get("frames"))
            samples = [face.analyze_frame(f) for f in frames]
            embeddings = face.enroll_embeddings(samples, direction)
        except FaceError as e:
            log_event(request, "face_enroll_failed", user=actor)
            return Response({"detail": str(e)}, status=status.HTTP_400_BAD_REQUEST)

        with transaction.atomic():
            template = FaceTemplate.objects.create(
                user=actor, name="Face", confirmed=True,
                template=face.encrypt_templates(embeddings),
            )
            codes = None
            if not is_registrant and not StaticDevice.objects.filter(user=actor).exists():
                codes = [format_backup_code(c) for c in generate_backup_codes(actor)]
        log_event(request, "face_enrolled", user=actor, biometric_consent=True)

        if is_registrant:
            request.session.pop(ENROLL_SESSION_KEY, None)
            return Response(
                {"detail": "Face saved. Your registration now waits for administrator approval."},
                status=status.HTTP_201_CREATED,
            )
        request.session.cycle_key()
        mark_user_verified(request, actor)
        return no_store(
            Response({"mfa": "verified", "backup_codes": codes}, status=status.HTTP_201_CREATED)
        )


class FaceVerifyView(FaceBaseView):
    """Sign-in step 2: the face check after the password."""

    def post(self, request):
        user = request.user
        if not user.is_authenticated:
            return Response({"detail": "Not allowed."}, status=status.HTTP_403_FORBIDDEN)
        template = FaceTemplate.objects.filter(user=user, confirmed=True).first()
        if template is None:
            return Response(
                {"detail": "No face is enrolled for this account."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        recent_failures = AuditLog.objects.filter(
            user=user, action="face_failed", created_at__gte=timezone.now() - FAILURE_WINDOW
        ).count()
        if recent_failures >= MAX_FAILURES:
            return Response(
                {"detail": "Too many failed face checks. Try again later or use another method."},
                status=status.HTTP_429_TOO_MANY_REQUESTS,
            )
        direction = face.pop_challenge(request.session)
        if direction is None:
            return Response(
                {"detail": "The prompt expired. Please start again."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        try:
            frames = face.decode_frames(request.data.get("frames"))
            samples = [face.analyze_frame(f) for f in frames]
            stored = face.decrypt_templates(template.template)
            matched, score = face.verify_samples(samples, direction, stored)
        except FaceError as e:
            log_event(request, "face_failed", user=user, reason="capture")
            return Response({"detail": str(e)}, status=status.HTTP_400_BAD_REQUEST)

        if not matched:
            log_event(request, "face_failed", user=user, reason="no_match")
            return Response(FACE_FAILED, status=status.HTTP_400_BAD_REQUEST)

        template.last_used_at = timezone.now()
        template.save(update_fields=["last_used_at"])
        request.session.cycle_key()
        mark_user_verified(request, user)
        log_event(request, "face_success", user=user, score=round(score, 3))
        return Response({"mfa": "verified"})