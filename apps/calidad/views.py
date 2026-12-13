"""Panel de BioTour: reseñas por revisar."""
from django.contrib import messages
from django.core.exceptions import ValidationError
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from apps.cuentas.permisos import solo_administrador

from . import resenas as servicio
from .models import EstadoResena, Resena


@solo_administrador
def resenas(request):
    estado = request.GET.get('estado', EstadoResena.PENDIENTE)
    consulta = Resena.objects.select_related('emprendimiento')
    if estado in EstadoResena.values:
        consulta = consulta.filter(estado=estado)
    return render(request, 'panel/resenas.html', {
        'seccion': 'resenas', 'resenas': consulta, 'estado': estado, 'estados': EstadoResena.choices,
        'pendientes': Resena.objects.filter(estado=EstadoResena.PENDIENTE).count(),
    })


@require_POST
@solo_administrador
def moderar(request, pk):
    resena = get_object_or_404(Resena, pk=pk)
    try:
        if request.POST.get('accion') == 'publicar':
            servicio.publicar(resena, request.user)
            messages.success(request, 'Reseña publicada.')
        elif request.POST.get('accion') == 'rechazar':
            servicio.rechazar(resena, request.user, request.POST.get('motivo', ''))
            messages.success(request, 'Reseña rechazada.')
        else:
            raise ValidationError('Acción no válida.')
    except ValidationError as error:
        messages.error(request, ' '.join(error.messages))
    return redirect('calidad:resenas')
