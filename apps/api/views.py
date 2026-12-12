"""API de integración con el módulo de Reservas (solo lectura)."""
from django.shortcuts import get_object_or_404
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from apps.afiliacion.models import Modalidad
from apps.emprendimientos.models import EstadoEmprendimiento, Emprendimiento

from .permisos import TokenModuloReservas
from .serializers import ESTADOS_VIGENTES, EmprendimientoReservasSerializer

BASE = (Emprendimiento.objects.filter(tipo_formalizacion=Modalidad.FORMAL)
        .select_related('comuna', 'categoria', 'suscripcion', 'formal__politica')
        .prefetch_related('formal__politica__tramos'))


@api_view(['GET'])
@permission_classes([AllowAny])
def estado(request):
    """Permite al módulo de Reservas comprobar que la API está disponible."""
    return Response({'servicio': 'BioTour Portal', 'estado': 'ok'})


@api_view(['GET'])
@permission_classes([TokenModuloReservas])
def emprendimientos(request):
    """Lista los emprendimientos formales que hoy pueden recibir reservas."""
    vigentes = BASE.filter(estado=EstadoEmprendimiento.PUBLICADO, suscripcion__estado__in=ESTADOS_VIGENTES)
    return Response(EmprendimientoReservasSerializer(vigentes.order_by('nombre'), many=True).data)


@api_view(['GET'])
@permission_classes([TokenModuloReservas])
def emprendimiento(request, pk):
    """Detalle de un emprendimiento formal. Reservas consulta 'acepta_reservas' antes de confirmar."""
    return Response(EmprendimientoReservasSerializer(get_object_or_404(BASE, pk=pk)).data)
