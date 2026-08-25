from django.db import models
from django.conf import  settings

# Create your models here.

class Message(models.Model):
    conversation = models.ForeignKey(
        "conversations.Conversation",
        on_delete = models.CASCADE,
        related_name = "messages"
    )

    sender = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete = models.CASCADE,
        related_name = "sent_messages"
    )

    content = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Message from {self.sender} : {self.content[:20]}..."

    