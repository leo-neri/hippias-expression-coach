# core/routing.py

from django.urls import path
from . import consumers

websocket_urlpatterns = [
    path("ws/expressions/", consumers.ExpressionConsumer.as_asgi()),
    path("ws/speech/", consumers.SpeechConsumer.as_asgi()),
]
