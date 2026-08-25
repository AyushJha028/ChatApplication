from django.shortcuts import render
from django.http import HttpResponse
from rest_framework import generics, permissions
from .models import Message
from .serializers import MessageSerializer

# Create your views here.

def home(request):
    return HttpResponse("Welcome to Chat Application !")

class MessageListCreateView(generics.ListCreateAPIView):
    serializer_class = MessageSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Message.objects.filter(conversation__participants=self.request.user)

    def perform_create(self, serializer):
        serializer.save(sender=self.request.user)

    