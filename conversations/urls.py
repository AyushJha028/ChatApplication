from django.urls import path
from . import views

urlpatterns = [
    path("", views.conversation_list, name="conversation_list"),  # HTML page
    path("api/", views.ConversationListCreateView.as_view(), name="conversation_api"),  # API endpoint
]
