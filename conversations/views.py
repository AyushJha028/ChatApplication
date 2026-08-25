from django.shortcuts import render, get_object_or_404
from rest_framework import generics, permissions
from .models import Conversation
from .serializers import ConversationSerializer

# API view for listing/creating conversations (JSON via DRF)
class ConversationListCreateView(generics.ListCreateAPIView):
    queryset = Conversation.objects.all()
    serializer_class = ConversationSerializer
    permission_classes = [permissions.IsAuthenticated]

    def perform_create(self, serializer):
        conversation = serializer.save()
        conversation.participants.add(self.request.user)

    def get_queryset(self):
        return Conversation.objects.filter(participants=self.request.user)



# Regular Django view for rendering the conversation list page
def conversation_list(request):
    conversations = Conversation.objects.filter(participants= request.user)
    return render(request, 'conversation_list.html', {'conversations': conversations})


# New view for rendering the chat page with conversation name + id
def chat_view(request, conversation_id):
    convo = get_object_or_404(Conversation, id=conversation_id)
    return render(
        request,
        'chat_test.html',
        {
            'conversation_id': convo.id,
            'conversation_name': getattr(convo, 'name', f'Conversation {convo.id}')
        }
    )
