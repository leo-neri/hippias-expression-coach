import os
import logging
import django

# Configuração do logger
logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)

# Criar um handler para console
console_handler = logging.StreamHandler()
console_handler.setLevel(logging.DEBUG)
formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
console_handler.setFormatter(formatter)
logger.addHandler(console_handler)

logger.debug("Iniciando configuração ASGI")

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'hippias.settings')
logger.debug("DJANGO_SETTINGS_MODULE configurado")
django.setup()

from django.core.asgi import get_asgi_application
from channels.routing import ProtocolTypeRouter, URLRouter
from channels.auth import AuthMiddlewareStack
from channels.security.websocket import AllowedHostsOriginValidator
from core.routing import websocket_urlpatterns

logger.debug("Configurando aplicação ASGI")

application = ProtocolTypeRouter({
    "http": get_asgi_application(),
    "websocket":
        AuthMiddlewareStack(
            URLRouter(websocket_urlpatterns)

    ),
})

logger.debug("Aplicação ASGI configurada com sucesso")
