from rest_framework import serializers

from accounts.models import User
from .models import Attachment, Conversation, Message, MessageReaction, Notification, StarredMessage

MESSAGING_ROLES = [User.Role.ADMIN, User.Role.DEPT_HEAD, User.Role.STAFF]


class ParticipantSerializer(serializers.ModelSerializer):
    profile_picture = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = ("id", "username", "first_name", "last_name", "department", "profile_picture")
        read_only_fields = fields

    def get_profile_picture(self, obj):
        return obj.profile_picture.url if obj.profile_picture else None


class AttachmentSerializer(serializers.ModelSerializer):
    url = serializers.SerializerMethodField()

    class Meta:
        model = Attachment
        fields = ("id", "url", "original_name", "content_type", "size")
        read_only_fields = fields

    def get_url(self, obj):
        return f"/api/messaging/attachments/{obj.id}/"


class ConversationSerializer(serializers.ModelSerializer):
    created_by = serializers.CharField(source="created_by.username", read_only=True)
    participants = serializers.SerializerMethodField()

    class Meta:
        model = Conversation
        fields = ("id", "subject", "created_by", "participants", "created_at", "updated_at")
        read_only_fields = fields

    def get_participants(self, obj):
        """Get participants from memberships."""
        return ParticipantSerializer(
            [m.user for m in obj.memberships.all()],
            many=True
        ).data


class MessageReactionSerializer(serializers.ModelSerializer):
    user = serializers.CharField(source="user.username", read_only=True)

    class Meta:
        model = MessageReaction
        fields = ("id", "emoji", "user", "created_at")
        read_only_fields = fields


class MessageSerializer(serializers.ModelSerializer):
    sender = serializers.CharField(source="sender.username", read_only=True)
    body = serializers.CharField(
        max_length=10000, trim_whitespace=True, required=False, allow_blank=True
    )
    attachments = AttachmentSerializer(many=True, read_only=True)
    read_by = serializers.SerializerMethodField()
    reactions = serializers.SerializerMethodField()
    reply_to = serializers.SerializerMethodField()
    is_starred = serializers.SerializerMethodField()

    class Meta:
        model = Message
        fields = ("id", "sender", "body", "created_at", "attachments", "read_by", "reactions", "reply_to", "edited", "edited_at", "deleted", "deleted_at", "pinned", "is_starred", "is_encrypted", "encrypted_payload", "encryption_key_id", "classification", "is_official_record")
        read_only_fields = ("id", "sender", "created_at", "attachments", "read_by", "reactions", "reply_to", "edited", "edited_at", "deleted", "deleted_at", "pinned", "is_starred", "is_encrypted", "encrypted_payload", "encryption_key_id", "classification", "is_official_record")

    def get_read_by(self, obj):
        """Returns a list of usernames who have read this message."""
        readers = obj.conversation.memberships.filter(
            last_read_at__gt=obj.created_at
        ).exclude(user=obj.sender).select_related("user")
        return [r.user.username for r in readers]

    def get_reactions(self, obj):
        """Returns reactions grouped by emoji with user list."""
        reactions = {}
        for reaction in obj.reactions.select_related("user").all():
            if reaction.emoji not in reactions:
                reactions[reaction.emoji] = {
                    "emoji": reaction.emoji,
                    "count": 0,
                    "users": []
                }
            reactions[reaction.emoji]["count"] += 1
            reactions[reaction.emoji]["users"].append(reaction.user.username)
        return list(reactions.values())

    def get_reply_to(self, obj):
        """Returns brief info about the message being replied to."""
        if obj.reply_to:
            return {
                "id": obj.reply_to.id,
                "sender": obj.reply_to.sender.username,
                "body": obj.reply_to.body[:200],
                "created_at": obj.reply_to.created_at.isoformat(),
            }
        return None

    def get_is_starred(self, obj):
        """Check if the requesting user has starred this message."""
        request = self.context.get("request")
        if request and request.user.is_authenticated:
            return obj.stars.filter(user=request.user).exists()
        return False


class ConversationCreateSerializer(serializers.Serializer):
    subject = serializers.CharField(max_length=200)
    participant_ids = serializers.ListField(
        child=serializers.IntegerField(), min_length=1, max_length=50
    )
    body = serializers.CharField(max_length=10000, required=False, allow_blank=True, default="")

    def validate_participant_ids(self, ids):
        unique_ids = set(ids)
        users = list(
            User.objects.filter(id__in=unique_ids, is_active=True, role__in=MESSAGING_ROLES)
        )
        if len(users) != len(unique_ids):
            raise serializers.ValidationError("One or more recipients are invalid.")
        return users


class NotificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Notification
        fields = ("id", "kind", "payload", "read_at", "created_at")
        read_only_fields = fields