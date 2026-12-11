"""Rutas del panel de BioTour."""
from django.urls import path

from . import views

app_name = 'panel'

urlpatterns = [
    path('', views.inicio, name='inicio'),
    path('solicitudes/', views.solicitudes, name='solicitudes'),
    path('solicitudes/<int:pk>/', views.solicitud_detalle, name='solicitud'),
    path('solicitudes/<int:pk>/resolver/', views.solicitud_resolver, name='solicitud_resolver'),
]
