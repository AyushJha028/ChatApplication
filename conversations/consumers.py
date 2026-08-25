import json
import jwt
from channels.generic.websocket import AsyncWebsocketConsumer
from asgiref.sync import sync_to_async
from channels.db import database_sync_to_async
from django.conf import settings


class ChatConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        # ✅ lazy imports inside connect
        from django.contrib.auth import get_user_model
        from conversations.models import Conversation
        from user_messages.models import Message

        User = get_user_model()

        self.conversation_id = self.scope['url_route']['kwargs']['conversation_id']
        self.room_group_name = f"chat_{self.conversation_id}"

        query_string = self.scope["query_string"].decode()
        token = query_string.split("token=")[-1] if "token=" in query_string else None
        self.scope["user"] = await get_user_from_token(token)

        if not self.scope["user"] or not getattr(self.scope["user"], "is_authenticated", False):
            await self.close()
            return

        is_participant = await sync_to_async(
            Conversation.objects.filter(
                id=self.conversation_id,
                participants=self.scope["user"]
            ).exists
        )()

        if not is_participant:
            await self.close()
            return

        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )
        await self.accept()

        last_messages = await sync_to_async(
            lambda: list(
                Message.objects.filter(conversation_id=self.conversation_id)
                .order_by("-timestamp")[:20]
            )
        )()

        for msg in reversed(last_messages):  # oldest first
            await self.send(text_data=json.dumps({
                "message": msg.content,
                "sender": msg.sender.username,
                "timestamp": str(msg.timestamp)
            }))

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(
            self.room_group_name,
            self.channel_name
        )

    async def receive(self, text_data):
        # ✅ lazy import inside receive
        from user_messages.models import Message

        data = json.loads(text_data)
        message_content = data['message']
        sender = self.scope["user"]

        message = await sync_to_async(Message.objects.create)(
            conversation_id=self.conversation_id,
            sender=sender,
            content=message_content
        )

        await self.channel_layer.group_send(
            self.room_group_name,
            {
                'type': 'chat_message',
                'message': message.content,
                'sender': sender.username,
                'timestamp': str(message.timestamp)
            }
        )

    async def chat_message(self, event):
        await self.send(text_data=json.dumps({
            'message': event['message'],
            'sender': event['sender'],
            'timestamp': event['timestamp']
        }))


@database_sync_to_async
def get_user_from_token(token):
    # ✅ lazy imports inside helper
    from django.contrib.auth import get_user_model
    from rest_framework_simplejwt.exceptions import InvalidToken, TokenError

    try:
        decoded = jwt.decode(token, settings.SECRET_KEY, algorithms=["HS256"])
        user_id = decoded.get("user_id")
        User = get_user_model()
        return User.objects.get(id=user_id)
    except (jwt.ExpiredSignatureError, jwt.DecodeError, User.DoesNotExist, InvalidToken, TokenError):
        return None
