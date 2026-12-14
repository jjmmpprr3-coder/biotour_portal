"""Membresías: "Mi membresía" para el emprendedor, pago, y panel de ingresos para BioTour."""
from datetime import datetime, time, timedelta

from django.contrib import messages
from django.core.exceptions import ValidationError
from django.db.models import Count, Sum
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST

from apps.cuentas.permisos import solo_administrador, solo_emprendedor

from . import servicios
from .models import EstadoPago, EstadoSuscripcion, PagoMembresia, Suscripcion
from .pasarela import PasarelaMercadoPago


@solo_emprendedor
def mi_membresia(request):
    servicios.actualizar_vencimientos()
    suscripciones = (Suscripcion.objects.filter(emprendimiento__emprendedor=request.user)
                     .select_related('emprendimiento', 'plan'))
    return render(request, 'membresias/mi_membresia.html',
                  {'suscripciones': suscripciones, 'hoy': timezone.localdate(),
                   'pagables': servicios.ESTADOS_PAGABLES})


@require_POST
@solo_emprendedor
def pagar(request, pk):
    s = get_object_or_404(Suscripcion, pk=pk, emprendimiento__emprendedor=request.user)
    try:
        _, url = servicios.iniciar_pago(s)
    except ValidationError as error:
        messages.error(request, ' '.join(error.messages))
        return redirect('membresias:mi_membresia')
    return redirect(url)


@solo_emprendedor
def pago_simulado(request, pk):
    """Pantalla que reemplaza a la pasarela real cuando PASARELA_PAGO=SIMULADA."""
    pago = get_object_or_404(PagoMembresia, pk=pk, suscripcion__emprendimiento__emprendedor=request.user,
                             pasarela='SIMULADA')
    if request.method == 'POST':
        servicios.confirmar_pago(pago, aprobado=request.POST.get('resultado') == 'aprobar')
        return redirect('membresias:retorno_pago', pk=pago.pk)
    return render(request, 'membresias/pago_simulado.html', {'pago': pago})


@solo_emprendedor
def retorno_pago(request, pk):
    pago = get_object_or_404(PagoMembresia, pk=pk, suscripcion__emprendimiento__emprendedor=request.user)
    if pago.estado == EstadoPago.APROBADO:
        messages.success(request, 'Pago aprobado. ¡Tu membresía está activa!')
    elif pago.estado == EstadoPago.RECHAZADO:
        messages.error(request, 'El pago fue rechazado. Puedes intentarlo nuevamente.')
    else:
        messages.info(request, 'Tu pago está en proceso. Te avisaremos cuando se confirme.')
    return redirect('membresias:mi_membresia')


@csrf_exempt
@require_POST
def webhook_mercadopago(request):
    """Aviso de Mercado Pago. Se consulta el estado real del pago a Mercado Pago antes de registrar nada."""
    id_pago_mp = request.GET.get('data.id') or request.GET.get('id')
    if not id_pago_mp:
        return HttpResponse(status=200)
    referencia, estado = PasarelaMercadoPago().consultar_estado(id_pago_mp)
    pago = PagoMembresia.objects.filter(pk=referencia).first()
    if pago and estado in (EstadoPago.APROBADO, EstadoPago.RECHAZADO):
        servicios.confirmar_pago(pago, aprobado=estado == EstadoPago.APROBADO)
    return HttpResponse(status=200)


@solo_administrador
def panel(request):
    """Ingresos de BioTour por membresías. Nunca muestra ventas ni reservas de los emprendedores."""
    servicios.actualizar_vencimientos()
    hoy = timezone.localdate()
    inicio_mes = hoy.replace(day=1)
    # Se compara con fecha y hora (no con __date) porque MySQL/MariaDB sin tablas de zonas horarias
    # devuelve NULL al convertir la hora y el ingreso del mes quedaba en $0.
    desde_inicio_mes = timezone.make_aware(datetime.combine(inicio_mes, time.min))
    aprobados = PagoMembresia.objects.filter(estado=EstadoPago.APROBADO)
    activas = Suscripcion.objects.filter(estado=EstadoSuscripcion.ACTIVA).select_related('plan')
    por_estado = {e: 0 for e in EstadoSuscripcion.values}
    for fila in Suscripcion.objects.values('estado').annotate(total=Count('id_suscripcion')):
        por_estado[fila['estado']] = fila['total']
    return render(request, 'panel/membresias.html', {
        'seccion': 'membresias',
        'ingresos_mes': aprobados.filter(fecha_pago__gte=desde_inicio_mes).aggregate(t=Sum('monto'))['t'] or 0,
        'ingresos_total': aprobados.aggregate(t=Sum('monto'))['t'] or 0,
        'ingreso_mensual_recurrente': sum(s.monto_mensual or 0 for s in activas),
        'por_estado': [(EstadoSuscripcion(e).label, t) for e, t in por_estado.items()],
        'por_vencer': (Suscripcion.objects.filter(estado=EstadoSuscripcion.EN_PRUEBA,
                                                  fecha_fin_prueba__lte=hoy + timedelta(days=7))
                       .select_related('emprendimiento', 'plan').order_by('fecha_fin_prueba')),
        'vencidas': Suscripcion.objects.filter(estado=EstadoSuscripcion.VENCIDA).select_related('emprendimiento', 'plan'),
        'pagos': PagoMembresia.objects.select_related('suscripcion__emprendimiento', 'plan')[:20],
    })
