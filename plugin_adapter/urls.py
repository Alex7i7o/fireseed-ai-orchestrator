# Developed by FireSeed - Fueling Innovation
from django.urls import path

from .views import OrchestratorChatView

urlpatterns = [
    path("ai/chat/", OrchestratorChatView.as_view(), name="plugin-ai-chat"),
]
