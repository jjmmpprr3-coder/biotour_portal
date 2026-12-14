"""Rutas principales del sistema. Cada módulo define sus propias rutas en apps/<modulo>/urls.py."""
from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path('', include('apps.portal.urls')),
    path('cuenta/', include('apps.cuentas.urls')),
    path('afiliate/', include('apps.afiliacion.urls')),
    path('emprendimientos/', include('apps.emprendimientos.urls')),
    path('membresias/', include('apps.membresias.urls')),
    # Gestión de emprendedores (T19); va antes de 'panel/' para que Django la encuentre primero.
    path('panel/emprendimientos/', include('apps.membresias.urls_gestion')),
    # Contenido del portal (T12).
    path('panel/contenido/', include('apps.contenido.urls')),
    # Calidad: reseñas por revisar, baja calificación y entrada de reseñas desde Reservas (T20 y T21).
    path('', include('apps.calidad.urls')),
    path('panel/', include('apps.panel.urls')),
    path('api/v1/', include('apps.api.urls')),
    # Cambio de idioma del portal: español, inglés y portugués (T15).
    path('i18n/', include('django.conf.urls.i18n')),
    path('admin-django/', admin.site.urls),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
