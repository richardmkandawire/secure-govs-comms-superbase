from datetime import timedelta

from django.contrib.auth import update_session_auth_hash
from django.contrib.auth.password_validation import validate_password
from django.core.files.base import ContentFile
from django.contrib.sessions.models import Session
from django.core.exceptions import ValidationError as DjangoValidationError
from django.core.validators import validate_email
from django.utils import timezone
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from audit.models import AuditLog
from audit.utils import log_event
from .mfa import backup_codes_remaining, mfa_methods
from .models import Department, User
from .permissions import IsVerifiedUser

BASE_FIELDS = ("first_name", "last_name", "email")
EXTRA_FIELDS = {User.Role.ADMIN: ("department",), User.Role.DEPT_HEAD: ("department",)}
MAX_PROFILE_PICTURE_BYTES = 5 * 1024 * 1024
MAX_PROFILE_PICTURE_PIXELS = 20_000_000


def editable_fields(user):
    return BASE_FIELDS + EXTRA_FIELDS.get(user.role, ())


def normalized_profile_picture(upload):
    from PIL import Image, ImageOps, UnidentifiedImageError

    if upload.size > MAX_PROFILE_PICTURE_BYTES:
        raise ValueError("Choose an image smaller than 5 MB.")
    try:
        upload.seek(0)
        with Image.open(upload) as image:
            if image.format not in {"JPEG", "PNG", "WEBP"}:
                raise ValueError("Use a JPEG, PNG, or WebP image.")
            if image.width * image.height > MAX_PROFILE_PICTURE_PIXELS:
                raise ValueError("Choose an image with fewer than 20 megapixels.")
            image.load()
            image = ImageOps.exif_transpose(image).convert("RGB")
            image.thumbnail((512, 512))
            output = ContentFile(b"", name="profile.jpg")
            image.save(output, format="JPEG", quality=85, optimize=True)
            output.seek(0)
            return output
    except (UnidentifiedImageError, OSError, Image.DecompressionBombError) as exc:
        raise ValueError("The uploaded file is not a valid image.") from exc


def profile_payload(user):
    return {
        "id": user.id, "username": user.username, "first_name": user.first_name,
        "last_name": user.last_name, "email": user.email, 
        "department": user.department.name if user.department else "",
        "profile_picture": user.profile_picture.url if user.profile_picture else None,
        "role": user.role, "date_joined": user.date_joined,
        "editable_fields": list(editable_fields(user)),
        "security": {"methods": mfa_methods(user), "backup_codes_remaining": backup_codes_remaining(user)},
    }


MAX_REAUTH_FAILURES, REAUTH_WINDOW = 5, timedelta(minutes=15)


def locked_out(user):
    return AuditLog.objects.filter(
        user=user, action="reauth_failed", created_at__gte=timezone.now() - REAUTH_WINDOW
    ).count() >= MAX_REAUTH_FAILURES


def check_current_password(request, user, value):
    if locked_out(user):
        return Response({"detail": "Too many wrong passwords. Try again in a few minutes."},
                        status=status.HTTP_429_TOO_MANY_REQUESTS)
    if not user.check_password(str(value or "")):
        log_event(request, "reauth_failed", user=user)
        return fail("Your current password is not correct.", "current_password")
    return None


def fail(message, field=None):
    return Response({field: [message]} if field else {"detail": message}, status=status.HTTP_400_BAD_REQUEST)


class ProfileView(APIView):
    permission_classes = [IsVerifiedUser]

    def get(self, request):
        return Response(profile_payload(request.user))

    def patch(self, request):
        user = request.user
        allowed = editable_fields(user)
        supported = {*allowed, "current_password", "profile_picture", "remove_profile_picture"}
        forbidden = [k for k in request.data if k not in supported]
        if forbidden:
            return fail("You cannot change: " + ", ".join(sorted(forbidden)) + ".")

        changes = {}
        picture = request.FILES.get("profile_picture")
        remove_picture_value = request.data.get("remove_profile_picture", False)
        remove_picture = str(remove_picture_value).strip().lower() in {"1", "true", "yes", "on"}
        if remove_picture_value not in (False, None, "", "0", "false", "False", "no", "off") and not remove_picture:
            return fail("Choose whether to remove the profile picture.", "remove_profile_picture")
        if picture and remove_picture:
            return fail("Upload a new picture or remove the current one, not both.")
        if picture:
            try:
                normalized = normalized_profile_picture(picture)
            except ValueError as exc:
                return fail(str(exc), "profile_picture")
            changes["profile_picture"] = normalized
        elif remove_picture and user.profile_picture:
            changes["profile_picture"] = None

        for field in ("first_name", "last_name"):
            if field in request.data:
                value = str(request.data[field]).strip()
                if not value or len(value) > 150:
                    return fail("Enter a name of up to 150 characters.", field)
                changes[field] = value
                
        if "department" in request.data:
            value = str(request.data["department"]).strip()
            if len(value) > 100:
                return fail("Up to 100 characters.", "department")
            if value:
                dept, _ = Department.objects.get_or_create(name=value)
                changes["department"] = dept
            else:
                changes["department"] = None

        if "email" in request.data:
            email = str(request.data["email"]).strip()
            try:
                validate_email(email)
            except DjangoValidationError:
                return fail("Enter a valid email address.", "email")
            if email.lower() != user.email.lower():
                if not request.data.get("current_password"):
                    return fail("Enter your current password to change your email.", "current_password")
                error = check_current_password(request, user, request.data.get("current_password"))
                if error:
                    return error
                if User.objects.filter(email__iexact=email).exclude(pk=user.pk).exists():
                    return fail("An account with this email already exists.", "email")
                changes["email"] = email

        old_picture_name = user.profile_picture.name if user.profile_picture else ""
        changes = {
            k: v for k, v in changes.items()
            if k == "profile_picture" or getattr(user, k) != v
        }
        if changes:
            for field, value in changes.items():
                setattr(user, field, value)
            user.save(update_fields=list(changes))
            new_picture_name = user.profile_picture.name if user.profile_picture else ""
            if old_picture_name and old_picture_name != new_picture_name:
                user.profile_picture.storage.delete(old_picture_name)
            log_event(request, "profile_updated", user=user, fields=sorted(changes))
        return Response(profile_payload(user))


class PasswordChangeView(APIView):
    permission_classes = [IsVerifiedUser]

    def post(self, request):
        user = request.user
        new = str(request.data.get("new_password", ""))
        error = check_current_password(request, user, request.data.get("current_password"))
        if error:
            return error
        if new != str(request.data.get("new_password_confirm", "")):
            return fail("Passwords do not match.", "new_password_confirm")
        try:
            validate_password(new, user=user)
        except DjangoValidationError as e:
            return Response({"new_password": list(e.messages)}, status=status.HTTP_400_BAD_REQUEST)

        user.set_password(new)
        user.save(update_fields=["password"])
        update_session_auth_hash(request, user)
        ended = 0
        for session in Session.objects.filter(expire_date__gt=timezone.now()).iterator():
            if (session.session_key != request.session.session_key
                    and session.get_decoded().get("_auth_user_id") == str(user.pk)):
                session.delete()
                ended += 1
        log_event(request, "password_changed", user=user, other_sessions_ended=ended)
        return Response({"detail": "Password changed. Other devices have been signed out."})