from channels.db import database_sync_to_async
from channels.generic.websocket import AsyncJsonWebsocketConsumer
from django.utils import timezone
from security.classification import can_access_classification

class ConversationConsumer(AsyncJsonWebsocketConsumer):
    async def connect(self):
        self.user = self.scope["user"]
        self.conv_id = self.scope["url_route"]["kwargs"]["conversation_id"]
        self.group_name = f"conv_{self.conv_id}"

        if not self.user.is_authenticated or not await self._is_member():
            await self.close(code=4403)
            return

        await self.channel_layer.group_add(self.group_name, self.channel_name)
        await self.accept()
        await self.send_json({"type": "connected", "conversation_id": self.conv_id})

    async def disconnect(self, code):
        if hasattr(self, "group_name"):
            await self.channel_layer.group_discard(self.group_name, self.channel_name)

    async def receive_json(self, content):
        if not await self._is_member():
            await self.close(code=4403)
            return

        action = content.get("type")

        if action == "ping":
            await self.send_json({"type": "pong"})

        elif action == "typing":
            await self.channel_layer.group_send(
                self.group_name,
                {
                    "type": "user_typing",
                    "username": self.user.username,
                    "is_typing": content.get("is_typing", False)
                }
            )

        elif action == "mark_read":
            await self._mark_read()
            await self.channel_layer.group_send(
                self.group_name,
                {
                    "type": "user_read",
                    "username": self.user.username
                }
            )

    # --- Handlers for group_send events ---

    async def message_created(self, event):
        if not await self._is_member():
            await self.close(code=4403)
            return
        classification = event.get("message", {}).get("classification", "PUBLIC")
        if not await self._can_access_classification(classification):
            return
        await self.send_json({"type": "message", "message": event["message"]})

    async def user_typing(self, event):
        # Don't send the typing indicator back to the person who is typing
        if event["username"] != self.user.username:
            await self.send_json({
                "type": "typing",
                "username": event["username"],
                "is_typing": event["is_typing"]
            })

    async def user_read(self, event):
        await self.send_json({"type": "read_receipt", "username": event["username"]})

    async def reaction_update(self, event):
        if not await self._is_member() or not await self._can_access_message(event["message_id"]):
            return
        await self.send_json({
            "type": "reaction",
            "message_id": event["message_id"],
            "reaction": event["reaction"]
        })

    # --- DB helpers ---

    @database_sync_to_async
    def _is_member(self):
        from .models import Conversation
        return Conversation.objects.filter(pk=self.conv_id, memberships__user=self.user).exists()

    @database_sync_to_async
    def _can_access_classification(self, classification):
        return can_access_classification(self.user, classification)

    @database_sync_to_async
    def _can_access_message(self, message_id):
        from .models import Message
        message = Message.objects.filter(pk=message_id).only("classification").first()
        return bool(message and can_access_classification(self.user, message.classification))

    @database_sync_to_async
    def _mark_read(self):
        from .models import Participant
        Participant.objects.filter(
            conversation_id=self.conv_id, user=self.user
        ).update(last_read_at=timezone.now())