"""Rutas del módulo Afiliación."""
from django.urls import path

from . import views_correccion

app_name = 'afiliacion'

urlpatterns = [
    path('corregir/<uuid:token>/', views_correccion.corregir_solicitud, name='corregir'),
    path('corregir/enviada/', views_correccion.correccion_enviada, name='correccion_enviada'),
]
