from rest_framework import serializers
from .models import Conversation
from django.contrib.auth import get_user_model

User = get_user_model()

class ConversationSerializer(serializers.ModelSerializer):
    participants = serializers.PrimaryKeyRelatedField(
        many = True,
        queryset = User.objects.all()
    )

    class Meta:
        model = Conversation
        fields = ['id','participants','created_at']
        