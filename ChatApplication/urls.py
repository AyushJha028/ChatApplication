"""
URL configuration for ChatApplication project.
"""
from django.contrib import admin
from django.urls import include, path 
from user_messages import views
from django.shortcuts import render
from django.conf import settings
from django.conf.urls.static import static
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from conversations.views import chat_view   # ✅ import the new chat_view

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('api/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('', views.home, name='home'),
    path('auth/', include('authentication.urls')),
    path('conversations/', include('conversations.urls')),
    path('user_messages/', include('user_messages.urls')),
    path("login/", lambda request: render(request, "login.html")),
    path("register/", lambda request: render(request, "register.html")),
    # ✅ use chat_view instead of lambda
    path("chat/<int:conversation_id>/", chat_view, name="chat"),
] + static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
