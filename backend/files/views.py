from datetime import timedelta

from django.db.models import Q
from django.http import FileResponse
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework import status
from rest_framework.parsers import FormParser, JSONParser, MultiPartParser
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.models import User
from accounts.permissions import module_permission
from audit.utils import log_event
from security.classification import accessible_classifications, can_access_classification
from .models import FileShare, FileVersion, SharedFile
from .scanning import scan_file
from .serializers import FileShareSerializer, FileVersionSerializer, SharedFileSerializer
from .signing import SIGNED_TTL, sign_file, verify_file_token

ALLOWED_TYPES = {
    "image/jpeg", "image/png", "image/gif", "image/webp",
    "application/pdf", "text/plain", "text/csv",
    "application/zip",
    "application/msword",
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    "application/vnd.ms-excel",
    "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    "audio/mpeg", "audio/mp3", "audio/wav", "audio/webm", "audio/ogg",
}
MAX_FILE_SIZE = 25 * 1024 * 1024
MAX_EXPIRY_DAYS = 30


def _active_shares():
    """Shares that have not expired."""
    return FileShare.objects.filter(Q(expires_at__isnull=True) | Q(expires_at__gt=timezone.now()))


def _is_admin(user):
    return bool(user.is_superuser or getattr(user, "role", None) == User.Role.ADMIN)


def _visible_file(user, pk):
    """A file the user owns or has been granted an active share to."""
    obj = SharedFile.objects.filter(pk=pk, is_deleted=False).first()
    if obj is None:
        return None
    if not can_access_classification(user, obj.classification):
        return None
    if obj.owner_id == user.id:
        return obj
    if _active_shares().filter(file=obj, shared_with=user).exists():
        obj._shared_with_me = True
        return obj
    return None


def _validate_upload(upload):
    """Return an error Response for an invalid upload, or None when acceptable."""
    if upload.size > MAX_FILE_SIZE:
        return Response({"detail": "File exceeds 25 MB."}, status=status.HTTP_400_BAD_REQUEST)
    if upload.content_type not in ALLOWED_TYPES:
        return Response(
            {"detail": f"{upload.content_type or 'unknown'} files are not allowed."},
            status=status.HTTP_400_BAD_REQUEST,
        )
    return None


def _scan_and_store(obj, request):
    """Scan the file's current content and persist the result on the object."""
    clean, detail = scan_file(obj.file.path)
    obj.scan_status = SharedFile.ScanStatus.CLEAN if clean else SharedFile.ScanStatus.INFECTED
    obj.scan_detail = detail[:255]
    obj.save(update_fields=["scan_status", "scan_detail"])
    if not clean:
        log_event(request, "file_scan_flagged", user=request.user, file_id=obj.id, detail=detail)


def _record_version(obj, request, note=""):
    """Archive the file's current content as a new immutable FileVersion."""
    version = FileVersion(
        file=obj,
        version=obj.current_version,
        size=obj.size,
        content_type=obj.content_type or "",
        note=str(note or "")[:255],
        uploaded_by=request.user,
    )
    version.blob.name = obj.file.name
    version.save()
    return version


class SharedFileListCreateView(APIView):
    permission_classes = [IsAuthenticated, module_permission("files")]
    parser_classes = [JSONParser, MultiPartParser, FormParser]

    def get(self, request):
        me = request.user
        allowed = accessible_classifications(me)
        owned = list(
            SharedFile.objects.filter(owner=me, is_deleted=False, classification__in=allowed)
        )
        shared_ids = _active_shares().filter(
            shared_with=me,
            file__classification__in=allowed,
        ).values_list("file_id", flat=True)
        shared = list(
            SharedFile.objects.filter(id__in=shared_ids, is_deleted=False).exclude(owner=me)
        )
        for obj in shared:
            obj._shared_with_me = True
        items = owned + shared
        items.sort(key=lambda f: f.created_at, reverse=True)
        return Response(
            SharedFileSerializer(items, many=True, context={"request": request}).data
        )

    def post(self, request):
        upload = request.FILES.get("file")
        if not upload:
            return Response({"detail": "A file is required."}, status=status.HTTP_400_BAD_REQUEST)
        error = _validate_upload(upload)
        if error is not None:
            return error

        classification = str(
            request.data.get("classification", SharedFile.Classification.PUBLIC)
        ).upper()
        if classification not in SharedFile.Classification.values:
            return Response({"detail": "Invalid classification."}, status=status.HTTP_400_BAD_REQUEST)
        if not can_access_classification(request.user, classification):
            return Response(
                {"detail": "Your clearance does not allow this classification."},
                status=status.HTTP_403_FORBIDDEN,
            )

        obj = SharedFile.objects.create(
            owner=request.user,
            file=upload,
            original_name=upload.name,
            content_type=upload.content_type or "",
            size=upload.size,
            description=str(request.data.get("description", "") or "")[:500],
            classification=classification,
        )
        _record_version(obj, request, note="Initial upload")
        _scan_and_store(obj, request)
        log_event(request, "file_uploaded", user=request.user, file_id=obj.id, size=obj.size)
        return Response(
            SharedFileSerializer(obj, context={"request": request}).data,
            status=status.HTTP_201_CREATED,
        )


class SharedFileDetailView(APIView):
    permission_classes = [IsAuthenticated, module_permission("files")]

    def get(self, request, pk):
        obj = _visible_file(request.user, pk)
        if obj is None:
            return Response({"detail": "Not found."}, status=status.HTTP_404_NOT_FOUND)
        return Response(SharedFileSerializer(obj, context={"request": request}).data)

    def delete(self, request, pk):
        obj = get_object_or_404(SharedFile, pk=pk, is_deleted=False)
        if not can_access_classification(request.user, obj.classification):
            return Response({"detail": "Not found."}, status=status.HTTP_404_NOT_FOUND)
        if obj.owner_id != request.user.id and not _is_admin(request.user):
            return Response(
                {"detail": "Only the owner can delete this file."},
                status=status.HTTP_403_FORBIDDEN,
            )
        obj.is_deleted = True
        obj.save(update_fields=["is_deleted"])
        log_event(request, "file_deleted", user=request.user, file_id=obj.id)
        return Response({"detail": "File deleted."})


class FileDownloadView(APIView):
    permission_classes = [IsAuthenticated, module_permission("files")]

    def get_permissions(self):
        """A valid ``?sig=`` token bypasses session auth (checked in ``get``)."""
        if self.request.query_params.get("sig"):
            return []
        return [IsAuthenticated(), module_permission("files")()]

    def get(self, request, pk):
        sig = request.query_params.get("sig")
        if sig:
            return self._signed_download(request, pk, sig)

        obj = _visible_file(request.user, pk)
        if obj is None:
            return Response({"detail": "Not found."}, status=status.HTTP_404_NOT_FOUND)
        if obj.owner_id != request.user.id:
            share = _active_shares().filter(file=obj, shared_with=request.user).first()
            if share and share.access == FileShare.Access.VIEW:
                return Response(
                    {"detail": "This share is view-only."},
                    status=status.HTTP_403_FORBIDDEN,
                )
        if obj.scan_status == SharedFile.ScanStatus.INFECTED:
            return Response(
                {"detail": "This file is blocked because it failed a malware scan."},
                status=status.HTTP_403_FORBIDDEN,
            )
        log_event(request, "file_downloaded", user=request.user, file_id=obj.id)
        return FileResponse(
            obj.file.open("rb"),
            as_attachment=True,
            filename=obj.original_name,
            content_type=obj.content_type or "application/octet-stream",
        )

    def _signed_download(self, request, pk, sig):
        user_id = verify_file_token(sig, pk)
        if user_id is None:
            return Response(
                {"detail": "This download link is invalid or has expired."},
                status=status.HTTP_403_FORBIDDEN,
            )
        obj = SharedFile.objects.filter(pk=pk, is_deleted=False).first()
        user = User.objects.filter(pk=user_id).first()
        if obj is None or user is None:
            return Response({"detail": "Not found."}, status=status.HTTP_404_NOT_FOUND)
        if obj.owner_id != user.id and not _active_shares().filter(
            file=obj,
            shared_with=user,
        ).exists():
            return Response({"detail": "Not found."}, status=status.HTTP_404_NOT_FOUND)
        if not can_access_classification(user, obj.classification):
            return Response({"detail": "Not found."}, status=status.HTTP_404_NOT_FOUND)
        if obj.owner_id != user.id:
            share = _active_shares().filter(file=obj, shared_with=user).first()
            if share and share.access == FileShare.Access.VIEW:
                return Response(
                    {"detail": "This share is view-only."},
                    status=status.HTTP_403_FORBIDDEN,
                )
        if obj.scan_status == SharedFile.ScanStatus.INFECTED:
            return Response(
                {"detail": "This file is blocked because it failed a malware scan."},
                status=status.HTTP_403_FORBIDDEN,
            )
        log_event(request, "file_signed_download", user=user, file_id=obj.id)
        return FileResponse(
            obj.file.open("rb"),
            as_attachment=True,
            filename=obj.original_name,
            content_type=obj.content_type or "application/octet-stream",
        )


class FileShareListCreateView(APIView):
    permission_classes = [IsAuthenticated, module_permission("files")]

    def get(self, request):
        shares = FileShare.objects.filter(
            created_by=request.user,
            file__classification__in=accessible_classifications(request.user),
        ).select_related("file", "shared_with")
        return Response(FileShareSerializer(shares, many=True).data)

    def post(self, request):
        file_id = request.data.get("file_id")
        if not file_id:
            return Response({"detail": "file_id is required."}, status=status.HTTP_400_BAD_REQUEST)
        obj = SharedFile.objects.filter(pk=file_id, owner=request.user, is_deleted=False).first()
        if obj is None:
            return Response(
                {"detail": "You can only share files you own."},
                status=status.HTTP_403_FORBIDDEN,
            )
        if not can_access_classification(request.user, obj.classification):
            return Response({"detail": "Not found."}, status=status.HTTP_404_NOT_FOUND)

        recipient = None
        recipient_id = request.data.get("user_id")
        if recipient_id not in (None, "", "null"):
            recipient = User.objects.filter(pk=recipient_id, is_active=True).first()
            if recipient is None:
                return Response({"detail": "Recipient not found."}, status=status.HTTP_404_NOT_FOUND)
            if not can_access_classification(recipient, obj.classification):
                return Response(
                    {"detail": "The recipient does not have clearance for this file."},
                    status=status.HTTP_403_FORBIDDEN,
                )
        elif obj.classification != SharedFile.Classification.PUBLIC:
            return Response(
                {"detail": "Classified files cannot be shared with an open link."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        access = request.data.get("access") or FileShare.Access.DOWNLOAD
        if access not in [choice[0] for choice in FileShare.Access.choices]:
            return Response({"detail": "Invalid access level."}, status=status.HTTP_400_BAD_REQUEST)

        expires_at = None
        days = request.data.get("expires_in_days")
        if days not in (None, "", "null"):
            try:
                days = int(days)
            except (TypeError, ValueError):
                return Response({"detail": "expires_in_days must be a whole number."}, status=status.HTTP_400_BAD_REQUEST)
            if days < 1 or days > MAX_EXPIRY_DAYS:
                return Response(
                    {"detail": f"Expiry must be between 1 and {MAX_EXPIRY_DAYS} days."},
                    status=status.HTTP_400_BAD_REQUEST,
                )
            expires_at = timezone.now() + timedelta(days=days)

        share = FileShare.objects.create(
            file=obj,
            shared_with=recipient,
            access=access,
            expires_at=expires_at,
            created_by=request.user,
        )
        log_event(
            request, "file_shared", user=request.user, file_id=obj.id,
            share_id=share.id, with_user=recipient.username if recipient else "link",
        )
        return Response(FileShareSerializer(share).data, status=status.HTTP_201_CREATED)


class FileShareDetailView(APIView):
    permission_classes = [IsAuthenticated, module_permission("files")]

    def delete(self, request, share_id):
        share = FileShare.objects.filter(pk=share_id, created_by=request.user).first()
        if share is None:
            return Response({"detail": "Not found."}, status=status.HTTP_404_NOT_FOUND)
        log_event(request, "file_share_revoked", user=request.user, share_id=share_id)
        share.delete()
        return Response({"detail": "Share revoked."})


class LinkDownloadView(APIView):
    permission_classes = [IsAuthenticated, module_permission("files")]

    def get(self, request, token):
        share = _active_shares().select_related("file").filter(token=token).first()
        if share is None or share.file.is_deleted:
            return Response(
                {"detail": "This link is invalid or has expired."},
                status=status.HTTP_404_NOT_FOUND,
            )
        if share.shared_with_id is not None and (
            not request.user.is_authenticated or request.user.id != share.shared_with_id
        ):
            return Response(
                {"detail": "This link is not available to this account."},
                status=status.HTTP_404_NOT_FOUND,
            )
        share.accessed_count += 1
        share.last_accessed_at = timezone.now()
        share.save(update_fields=["accessed_count", "last_accessed_at"])
        obj = share.file
        if obj.classification != SharedFile.Classification.PUBLIC:
            return Response(
                {"detail": "Classified files cannot be retrieved with an open link."},
                status=status.HTTP_403_FORBIDDEN,
            )
        if obj.scan_status == SharedFile.ScanStatus.INFECTED:
            return Response(
                {"detail": "This file is blocked because it failed a malware scan."},
                status=status.HTTP_403_FORBIDDEN,
            )
        log_event(request, "file_link_accessed", user=request.user, file_id=obj.id, share_id=share.id)
        return FileResponse(
            obj.file.open("rb"),
            as_attachment=True,
            filename=obj.original_name,
            content_type=obj.content_type or "application/octet-stream",
        )


class FileVersionListView(APIView):
    permission_classes = [IsAuthenticated, module_permission("files")]
    parser_classes = [JSONParser, MultiPartParser, FormParser]

    def get(self, request, pk):
        obj = SharedFile.objects.filter(pk=pk, is_deleted=False).first()
        if obj is None or not can_access_classification(request.user, obj.classification):
            return Response({"detail": "Not found."}, status=status.HTTP_404_NOT_FOUND)
        if obj.owner_id != request.user.id and not _is_admin(request.user):
            share = _active_shares().filter(file=obj, shared_with=request.user).first()
            if share is None or share.access != FileShare.Access.DOWNLOAD:
                return Response(
                    {"detail": "You do not have access to this file's history."},
                    status=status.HTTP_403_FORBIDDEN,
                )
        versions = obj.versions.select_related("uploaded_by")
        return Response(FileVersionSerializer(versions, many=True).data)

    def post(self, request, pk):
        obj = get_object_or_404(SharedFile, pk=pk, is_deleted=False)
        if not can_access_classification(request.user, obj.classification):
            return Response({"detail": "Not found."}, status=status.HTTP_404_NOT_FOUND)
        if obj.owner_id != request.user.id and not _is_admin(request.user):
            return Response(
                {"detail": "Only the owner can upload a new version."},
                status=status.HTTP_403_FORBIDDEN,
            )
        upload = request.FILES.get("file")
        if not upload:
            return Response({"detail": "A file is required."}, status=status.HTTP_400_BAD_REQUEST)
        error = _validate_upload(upload)
        if error is not None:
            return error

        obj.file = upload
        obj.original_name = upload.name
        obj.content_type = upload.content_type or ""
        obj.size = upload.size
        obj.current_version += 1
        obj.save(
            update_fields=["file", "original_name", "content_type", "size", "current_version"]
        )
        _record_version(obj, request, note=str(request.data.get("note", "") or ""))
        _scan_and_store(obj, request)
        log_event(
            request, "file_version_uploaded", user=request.user,
            file_id=obj.id, version=obj.current_version,
        )
        return Response(
            SharedFileSerializer(obj, context={"request": request}).data,
            status=status.HTTP_201_CREATED,
        )


class FileVersionRestoreView(APIView):
    permission_classes = [IsAuthenticated, module_permission("files")]

    def post(self, request, pk, version):
        obj = get_object_or_404(SharedFile, pk=pk, is_deleted=False)
        if not can_access_classification(request.user, obj.classification):
            return Response({"detail": "Not found."}, status=status.HTTP_404_NOT_FOUND)
        if obj.owner_id != request.user.id and not _is_admin(request.user):
            return Response(
                {"detail": "Only the owner can restore a version."},
                status=status.HTTP_403_FORBIDDEN,
            )
        if obj.scan_status == SharedFile.ScanStatus.INFECTED:
            return Response(
                {"detail": "This file is blocked because it failed a malware scan."},
                status=status.HTTP_403_FORBIDDEN,
            )
        snapshot = obj.versions.filter(version=version).first()
        if snapshot is None:
            return Response({"detail": "Version not found."}, status=status.HTTP_404_NOT_FOUND)

        obj.file.name = snapshot.blob.name
        obj.content_type = snapshot.content_type or obj.content_type
        obj.size = snapshot.size
        obj.current_version += 1
        obj.save(update_fields=["file", "content_type", "size", "current_version"])
        _record_version(obj, request, note=f"Restored from version {version}")
        log_event(
            request, "file_version_restored", user=request.user,
            file_id=obj.id, version=version,
        )
        return Response(SharedFileSerializer(obj, context={"request": request}).data)


class SignedDownloadLinkView(APIView):
    permission_classes = [IsAuthenticated, module_permission("files")]

    def get(self, request, pk):
        obj = _visible_file(request.user, pk)
        if obj is None:
            return Response({"detail": "Not found."}, status=status.HTTP_404_NOT_FOUND)
        if obj.owner_id != request.user.id:
            share = _active_shares().filter(file=obj, shared_with=request.user).first()
            if share and share.access == FileShare.Access.VIEW:
                return Response(
                    {"detail": "This share is view-only."},
                    status=status.HTTP_403_FORBIDDEN,
                )
        if obj.scan_status == SharedFile.ScanStatus.INFECTED:
            return Response(
                {"detail": "This file is blocked because it failed a malware scan."},
                status=status.HTTP_403_FORBIDDEN,
            )
        token = sign_file(request.user.id, obj.id)
        log_event(request, "file_signed_link_issued", user=request.user, file_id=obj.id)
        return Response({
            "url": f"/api/files/{obj.id}/download/?sig={token}",
            "expires_in": SIGNED_TTL,
        })
