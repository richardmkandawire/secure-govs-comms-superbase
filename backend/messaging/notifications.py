from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer

from notifications.services import create_notification

def notify_conversation(conversation, sender, message_id):
    for p in conversation.memberships.exclude(user=sender).select_related("user"):
        create_notification(
            user=p.user,
            kind="message",
            payload={
                "conversation_id": conversation.id,
                "message_id": message_id,
                "subject": conversation.subject,
                "from": sender.username,
            },
        )

def notify_approved(user, role, by_username):
    create_notification(
        user=user,
        kind="approved",
        payload={"role": role, "by": by_username},
    )

def notify_rejected(user, by_username):
    create_notification(
        user=user,
        kind="rejected",
        payload={"by": by_username},
    )

def notify_mfa_reset(user, by_username):
    create_notification(
        user=user,
        kind="mfa_reset",
        payload={"by": by_username},
    )

def broadcast_message(conversation_id, message_payload):
    layer = get_channel_layer()
    if layer is None:
        return
    event_type = message_payload.get("type", "message.created")
    if event_type == "reaction":
        async_to_sync(layer.group_send)(
            f"conv_{conversation_id}",
            {"type": "reaction.update", **message_payload},
        )
    else:
        async_to_sync(layer.group_send)(
            f"conv_{conversation_id}",
            {"type": "message.created", "message": message_payload},
        )