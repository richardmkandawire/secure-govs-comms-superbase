from datetime import timedelta
from django.core.files.uploadedfile import UploadedFile
from django.db import transaction
from django.db.models import Max, Q
from django.http import FileResponse
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework import status
from rest_framework.parsers import FormParser, JSONParser, MultiPartParser
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.permissions import IsVerifiedUser, module_permission
from audit.utils import log_event
from security.classification import accessible_classifications, can_access_classification
from .models import Attachment, Conversation, Message, MessageReaction, OfficialRecord, Participant, StarredMessage
from .notifications import broadcast_message, notify_conversation
from .records import archive_official_message, verify_official_record_chain
from .serializers import (
    ConversationCreateSerializer,
    ConversationSerializer,
    MessageReactionSerializer,
    MessageSerializer,
)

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
MAX_FILE_SIZE = 20 * 1024 * 1024
MAX_FILES_PER_MESSAGE = 3
MAX_BODY_LENGTH = 10000


def conversation_for_user(user, pk):
    return get_object_or_404(Conversation.objects.filter(memberships__user=user), pk=pk)


def message_for_user(user, message_id):
    return get_object_or_404(
        Message.objects.filter(
            conversation__memberships__user=user,
            classification__in=accessible_classifications(user),
        ).select_related("conversation", "sender"),
        pk=message_id,
    )


class ConversationListCreateView(APIView):
    permission_classes = [IsVerifiedUser, module_permission("messaging")]

    def get(self, request):
        me = request.user
        qs = list(
            Conversation.objects.filter(memberships__user=me)
            .select_related("created_by")
            .prefetch_related("memberships")
            .annotate(last_from_others=Max(
                "messages__created_at",
                filter=(
                    ~Q(messages__sender=me)
                    & Q(messages__classification__in=accessible_classifications(me))
                ),
            ))
            .order_by("-updated_at")[:100]
        )
        read_at = dict(
            Participant.objects.filter(user=me, conversation__in=qs)
            .values_list("conversation_id", "last_read_at")
        )
        data = ConversationSerializer(qs, many=True).data
        for item, conv in zip(data, qs):
            seen = read_at.get(conv.id)
            item["unread"] = bool(conv.last_from_others and (seen is None or conv.last_from_others > seen))
        return Response(data)

    @transaction.atomic
    def post(self, request):
        s = ConversationCreateSerializer(data=request.data)
        s.is_valid(raise_exception=True)
        recipients = s.validated_data["participant_ids"]

        conv = Conversation.objects.create(subject=s.validated_data["subject"], created_by=request.user)
        members = {request.user, *recipients}
        Participant.objects.bulk_create([Participant(conversation=conv, user=u) for u in members])
        msg = None
        if s.validated_data["body"]:
            msg = Message.objects.create(
                conversation=conv, sender=request.user, body=s.validated_data["body"]
            )
            notify_conversation(conv, request.user, msg.id)
        log_event(
            request, "conversation_created", user=request.user,
            conversation_id=conv.id, message_id=msg.id if msg else None,
            participant_count=len(members),
        )
        return Response(ConversationSerializer(conv).data, status=status.HTTP_201_CREATED)


class ConversationDetailView(APIView):
    permission_classes = [IsVerifiedUser, module_permission("messaging")]

    def get(self, request, pk):
        conv = conversation_for_user(request.user, pk)
        return Response(ConversationSerializer(conv).data)

    @transaction.atomic
    def delete(self, request, pk):
        conv = conversation_for_user(request.user, pk)
        conversation_id = conv.pk
        Participant.objects.filter(conversation=conv, user=request.user).delete()
        remaining_participants = conv.memberships.count()

        if not remaining_participants:
            conv.delete()

        log_event(
            request, "conversation_deleted_for_user", user=request.user,
            conversation_id=conversation_id,
            remaining_participants=remaining_participants,
        )
        return Response(status=status.HTTP_204_NO_CONTENT)


class MessageListCreateView(APIView):
    permission_classes = [IsVerifiedUser, module_permission("messaging")]
    parser_classes = [JSONParser, MultiPartParser, FormParser]

    def get(self, request, pk):
        conv = conversation_for_user(request.user, pk)
        latest = (
            conv.messages.filter(classification__in=accessible_classifications(request.user))
            .select_related("sender")
            .prefetch_related("attachments")
            .order_by("-created_at")[:200]
        )
        messages = list(reversed(latest))
        Participant.objects.filter(conversation=conv, user=request.user).update(last_read_at=timezone.now())
        return Response(MessageSerializer(messages, many=True, context={"request": request}).data)

    @transaction.atomic
    def post(self, request, pk):
        conv = conversation_for_user(request.user, pk)
        files = request.FILES.getlist("attachments") or []

        if len(files) > MAX_FILES_PER_MESSAGE:
            return Response(
                {"detail": f"At most {MAX_FILES_PER_MESSAGE} files per message."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        for f in files:
            if not isinstance(f, UploadedFile):
                return Response({"detail": "Invalid upload."}, status=status.HTTP_400_BAD_REQUEST)
            if f.size > MAX_FILE_SIZE:
                return Response(
                    {"detail": f"{f.name} exceeds 20 MB."},
                    status=status.HTTP_400_BAD_REQUEST,
                )
            if f.content_type not in ALLOWED_TYPES:
                return Response(
                    {"detail": f"{f.content_type or 'unknown'} files are not allowed."},
                    status=status.HTTP_400_BAD_REQUEST,
                )

        body = str(request.data.get("body", "")).strip()
        encrypted_payload = str(request.data.get("encrypted_payload", "") or "").strip()
        encryption_key_id = str(request.data.get("encryption_key_id", "") or "").strip() or None
        is_encrypted = (
            str(request.data.get("is_encrypted", "")).strip().lower() in {"1", "true", "yes", "on"}
            and bool(encrypted_payload)
        )
        classification = str(request.data.get("classification", Message.Classification.PUBLIC)).upper()
        allowed_classifications = [value for value, _label in Message.Classification.choices]
        if classification not in allowed_classifications:
            return Response({"detail": "Invalid classification."}, status=status.HTTP_400_BAD_REQUEST)
        if not can_access_classification(request.user, classification):
            return Response(
                {"detail": "Your clearance does not allow this classification."},
                status=status.HTTP_403_FORBIDDEN,
            )
        is_official_record = str(request.data.get("is_official_record", "")).lower() in {
            "1", "true", "yes", "on",
        }
        if classification != Message.Classification.PUBLIC and (
            not is_encrypted or files
        ):
            return Response(
                {"detail": "Restricted and confidential messages must be encrypted and cannot include unencrypted attachments."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        if is_official_record and (not is_encrypted or not encrypted_payload or files):
            return Response(
                {"detail": "Official records must contain an encrypted message and no unencrypted attachments."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        if not body and not files and not encrypted_payload:
            return Response(
                {"detail": "Add a message or a file."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        if len(body) > MAX_BODY_LENGTH:
            return Response(
                {"detail": "Message is too long."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        reply_to_id = request.data.get("reply_to_id")
        reply_to = None
        if reply_to_id:
            reply_to = get_object_or_404(
                Message.objects.filter(
                    conversation=conv,
                    classification__in=accessible_classifications(request.user),
                ),
                pk=reply_to_id,
            )

        msg = Message.objects.create(
            conversation=conv,
            sender=request.user,
            body=body,
            reply_to=reply_to,
            is_encrypted=is_encrypted,
            encrypted_payload=encrypted_payload if is_encrypted else "",
            encrypted_body=encrypted_payload if is_encrypted else "",
            encryption_key_id=encryption_key_id if is_encrypted else None,
            classification=classification,
            is_official_record=is_official_record,
        )
        if is_official_record:
            archive_official_message(msg)
        for f in files:
            Attachment.objects.create(
                message=msg, file=f, original_name=f.name,
                content_type=f.content_type, size=f.size,
            )
        Conversation.objects.filter(pk=conv.pk).update(updated_at=timezone.now())
        notify_conversation(conv, request.user, msg.id)
        log_event(
            request, "message_sent", user=request.user,
            conversation_id=conv.id, message_id=msg.id, attachment_count=len(files),
            classification=classification, official_record=is_official_record,
        )

        payload = MessageSerializer(msg).data
        broadcast_message(conv.id, payload)
        return Response(payload, status=status.HTTP_201_CREATED)


class AttachmentDownloadView(APIView):
    permission_classes = [IsVerifiedUser, module_permission("messaging")]

    def get(self, request, attachment_id):
        att = get_object_or_404(
            Attachment.objects.select_related("message__conversation"),
            pk=attachment_id,
        )
        if (
            not att.message.conversation.memberships.filter(user=request.user).exists()
            or not can_access_classification(request.user, att.message.classification)
        ):
            return Response({"detail": "Not found."}, status=status.HTTP_404_NOT_FOUND)
        return FileResponse(
            att.file.open("rb"),
            as_attachment=True,
            filename=att.original_name,
            content_type=att.content_type,
        )


class MessageSearchView(APIView):
    permission_classes = [IsVerifiedUser, module_permission("messaging")]

    def get(self, request):
        q = request.query_params.get("q", "").strip()
        if len(q) < 2:
            return Response({"detail": "Enter at least 2 characters."}, status=status.HTTP_400_BAD_REQUEST)

        convs = Conversation.objects.filter(memberships__user=request.user)
        msgs = (
            Message.objects.filter(
                conversation__in=convs,
                body__icontains=q,
                classification__in=accessible_classifications(request.user),
            )
            .select_related("sender", "conversation")
            .order_by("-created_at")[:50]
        )

        results = []
        for m in msgs:
            results.append({
                "message_id": m.id,
                "conversation_id": m.conversation_id,
                "conversation_subject": m.conversation.subject,
                "sender": m.sender.username,
                "body": m.body[:300],
                "created_at": m.created_at,
            })
        log_event(
            request, "message_search", user=request.user,
            query_length=len(q), result_count=len(results),
        )
        return Response({"count": len(results), "results": results})


class MessageReactionView(APIView):
    permission_classes = [IsVerifiedUser, module_permission("messaging")]

    def post(self, request, message_id):
        msg = message_for_user(request.user, message_id)
        if not msg.conversation.memberships.filter(user=request.user).exists():
            return Response({"detail": "Not found."}, status=status.HTTP_404_NOT_FOUND)

        emoji = request.data.get("emoji", "").strip()
        valid_emojis = [e[0] for e in MessageReaction.REACTION_CHOICES]
        if emoji not in valid_emojis:
            return Response(
                {"detail": "Invalid emoji. Valid emojis: " + ", ".join(valid_emojis)},
                status=status.HTTP_400_BAD_REQUEST,
            )

        reaction, created = MessageReaction.objects.get_or_create(
            message=msg, user=request.user, emoji=emoji
        )

        if not created:
            reaction.delete()
            log_event(
                request, "reaction_removed", user=request.user,
                message_id=msg.id, emoji=emoji,
            )
            return Response({"detail": "Reaction removed."})

        log_event(
            request, "reaction_added", user=request.user,
            message_id=msg.id, emoji=emoji,
        )

        reactions = []
        for r in msg.reactions.select_related("user").all():
            reactions.append({
                "emoji": r.emoji,
                "user": r.user.username,
                "created_at": r.created_at.isoformat(),
            })

        broadcast_message(msg.conversation_id, {
            "type": "reaction",
            "message_id": msg.id,
            "reaction": reactions,
        })
        return Response({"detail": "Reaction added."}, status=status.HTTP_201_CREATED)


class MessageEditView(APIView):
    permission_classes = [IsVerifiedUser, module_permission("messaging")]
    EDIT_WINDOW_MINUTES = 5

    def patch(self, request, message_id):
        msg = message_for_user(request.user, message_id)

        if msg.sender != request.user:
            return Response({"detail": "You can only edit your own messages."}, status=status.HTTP_403_FORBIDDEN)

        if msg.deleted:
            return Response({"detail": "Cannot edit deleted messages."}, status=status.HTTP_400_BAD_REQUEST)

        if msg.is_encrypted:
            return Response({"detail": "Encrypted messages cannot be edited."}, status=status.HTTP_400_BAD_REQUEST)

        time_since_creation = timezone.now() - msg.created_at
        if time_since_creation > timedelta(minutes=self.EDIT_WINDOW_MINUTES):
            return Response(
                {"detail": f"Messages can only be edited within {self.EDIT_WINDOW_MINUTES} minutes."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        new_body = request.data.get("body", "").strip()
        if not new_body:
            return Response({"detail": "Message body cannot be empty."}, status=status.HTTP_400_BAD_REQUEST)

        if len(new_body) > MAX_BODY_LENGTH:
            return Response({"detail": "Message is too long."}, status=status.HTTP_400_BAD_REQUEST)

        msg.body = new_body
        msg.edited = True
        msg.edited_at = timezone.now()
        msg.save()

        log_event(
            request, "message_edited", user=request.user,
            message_id=msg.id,
        )

        payload = MessageSerializer(msg).data
        broadcast_message(msg.conversation_id, {
            "type": "message_edited",
            "message_id": msg.id,
            "message": payload,
        })
        return Response(payload)


class MessageDeleteView(APIView):
    permission_classes = [IsVerifiedUser, module_permission("messaging")]

    def delete(self, request, message_id):
        msg = message_for_user(request.user, message_id)

        if msg.sender != request.user:
            return Response({"detail": "You can only delete your own messages."}, status=status.HTTP_403_FORBIDDEN)

        if msg.deleted:
            return Response({"detail": "Message already deleted."}, status=status.HTTP_400_BAD_REQUEST)

        msg.deleted = True
        msg.deleted_at = timezone.now()
        msg.body = ""
        msg.save()

        log_event(
            request, "message_deleted", user=request.user,
            message_id=msg.id,
        )

        broadcast_message(msg.conversation_id, {
            "type": "message_deleted",
            "message_id": msg.id,
        })
        return Response({"detail": "Message deleted."})


class MessageForwardView(APIView):
    permission_classes = [IsVerifiedUser, module_permission("messaging")]

    def post(self, request, message_id):
        original_msg = message_for_user(request.user, message_id)

        if not original_msg.conversation.memberships.filter(user=request.user).exists():
            return Response({"detail": "Not found."}, status=status.HTTP_404_NOT_FOUND)

        target_conv_id = request.data.get("target_conversation_id")
        if not target_conv_id:
            return Response({"detail": "target_conversation_id is required."}, status=status.HTTP_400_BAD_REQUEST)

        target_conv = get_object_or_404(
            Conversation.objects.filter(memberships__user=request.user),
            pk=target_conv_id,
        )

        forward_body = request.data.get("body", "").strip() or f"Forwarded message from {original_msg.sender.username}"
        forwarded_body = f"{forward_body}\n\n---\n{original_msg.body}"

        new_msg = Message.objects.create(
            conversation=target_conv,
            sender=request.user,
            body=forwarded_body,
            classification=original_msg.classification,
        )

        log_event(
            request, "message_forwarded", user=request.user,
            original_message_id=original_msg.id,
            target_conversation_id=target_conv.id,
            new_message_id=new_msg.id,
        )

        payload = MessageSerializer(new_msg).data
        broadcast_message(target_conv.id, {
            "type": "message",
            "message": payload,
        })
        return Response(payload, status=status.HTTP_201_CREATED)


class MessageStarView(APIView):
    permission_classes = [IsVerifiedUser, module_permission("messaging")]

    def post(self, request, message_id):
        msg = message_for_user(request.user, message_id)
        if not msg.conversation.memberships.filter(user=request.user).exists():
            return Response({"detail": "Not found."}, status=status.HTTP_404_NOT_FOUND)

        star, created = StarredMessage.objects.get_or_create(
            message=msg, user=request.user
        )

        if not created:
            star.delete()
            log_event(
                request, "message_unstarred", user=request.user,
                message_id=msg.id,
            )
            return Response({"detail": "Message unstarred."})

        log_event(
            request, "message_starred", user=request.user,
            message_id=msg.id,
        )
        return Response({"detail": "Message starred."}, status=status.HTTP_201_CREATED)


class MessagePinView(APIView):
    permission_classes = [IsVerifiedUser, module_permission("messaging")]

    def post(self, request, message_id):
        msg = message_for_user(request.user, message_id)
        if not msg.conversation.memberships.filter(user=request.user).exists():
            return Response({"detail": "Not found."}, status=status.HTTP_404_NOT_FOUND)

        msg.pinned = not msg.pinned
        msg.save()

        action = "pinned" if msg.pinned else "unpinned"
        log_event(
            request, f"message_{action}", user=request.user,
            message_id=msg.id,
        )

        broadcast_message(msg.conversation_id, {
            "type": "message_pinned",
            "message_id": msg.id,
            "pinned": msg.pinned,
        })
        return Response({"detail": f"Message {action}."})


class OfficialRecordListView(APIView):
    permission_classes = [IsVerifiedUser, module_permission("messaging")]

    def get(self, request):
        if not (request.user.is_superuser or request.user.role in {"admin", "dept_head"}):
            return Response(
                {"detail": "Only administrators and department heads can access the records archive."},
                status=status.HTTP_403_FORBIDDEN,
            )
        chain_verified = verify_official_record_chain(
            OfficialRecord.objects.order_by("id").iterator(chunk_size=1000)
        )
        records = list(OfficialRecord.objects.order_by("id")[:1000])
        return Response({
            "chain_verified": chain_verified,
            "records": [
                {
                    "id": record.id,
                    "message_id": record.message_id_snapshot,
                    "conversation_id": record.conversation_id_snapshot,
                    "sender": record.sender_username,
                    "classification": record.classification,
                    "encrypted_payload": record.encrypted_payload,
                    "created_at": record.created_at_snapshot,
                    "archived_at": record.archived_at,
                    "previous_hash": record.previous_hash,
                    "chain_hash": record.chain_hash,
                }
                for record in records
            ],
        })