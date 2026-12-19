"""
URL configuration for hippias project.
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from core.views import index
from core import routing

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', index, name='index'),
    # path('ws/', include(routing.websocket_urlpatterns)),
] + static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
