"""Reglas de negocio de las membresías."""
from datetime import timedelta

from django.utils import timezone

from .models import EstadoSuscripcion, Suscripcion


def iniciar_prueba_gratis(emprendimiento, plan, precio_acordado=None):
    """Crea la suscripción en prueba gratis al aprobar una afiliación (los días los define el plan)."""
    hoy = timezone.localdate()
    return Suscripcion.objects.create(
        emprendimiento=emprendimiento,
        plan=plan,
        precio_acordado=precio_acordado,
        estado=EstadoSuscripcion.EN_PRUEBA,
        fecha_inicio_prueba=hoy,
        fecha_fin_prueba=hoy + timedelta(days=plan.dias_prueba),
    )
