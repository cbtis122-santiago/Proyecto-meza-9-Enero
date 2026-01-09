from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.views.generic import RedirectView

urlpatterns = [
    # Redirigir la raíz a inicio
    path('', RedirectView.as_view(url='/inicio/', permanent=False)),
    
    # Admin de Django (OCULTO o con ruta diferente)
    path('django-admin/', admin.site.urls, name='django_admin'),
    
    # Tu aplicación store
    path('', include('store.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
