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
    path('panel/', include('apps.panel.urls')),
    path('api/v1/', include('apps.api.urls')),
    path('admin-django/', admin.site.urls),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
