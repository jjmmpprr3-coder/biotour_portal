"""Rutas del módulo Emprendimientos."""
from django.urls import path

from . import views

app_name = 'emprendimientos'

urlpatterns = [
    path('', views.buscador, name='buscar'),
]
