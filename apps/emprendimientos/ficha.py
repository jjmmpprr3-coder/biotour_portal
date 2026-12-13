"""
Ficha pública del emprendimiento (HU-03).

- Formal: ficha completa con fotos, videos, política de cancelación y botón para reservar
  en el módulo de Reservas.
- Informal: perfil general y botón de WhatsApp; sin reservas, sin precios y sin pago en línea (Ley 21.713).
Solo se muestran emprendimientos PUBLICADOS.
"""
from django.conf import settings
from django.shortcuts import get_object_or_404

from .models import EstadoEmprendimiento, Emprendimiento, TipoMedio


def obtener_ficha(pk):
    emprendimiento = get_object_or_404(
        Emprendimiento.objects.select_related('comuna', 'categoria').prefetch_related('intereses', 'medios'),
        pk=pk, estado=EstadoEmprendimiento.PUBLICADO)
    medios = list(emprendimiento.medios.all())
    datos = {
        'e': emprendimiento,
        'fotos': [m for m in medios if m.tipo == TipoMedio.FOTO],
        'videos': [m for m in medios if m.tipo == TipoMedio.VIDEO],
        'intereses': list(emprendimiento.intereses.all()),
        'politica': None,
        'tramos': [],
        'enlace_reserva': None,
        'enlace_whatsapp': None,
        # Solo las reseñas publicadas por BioTour (T20).
        'resenas': list(emprendimiento.resenas.filter(estado='PUBLICADA').order_by('-fecha_moderacion')[:10]),
    }
    if emprendimiento.es_formal and hasattr(emprendimiento, 'formal'):
        politica = emprendimiento.formal.politica
        datos['politica'] = politica
        datos['tramos'] = list(politica.tramos.all()) if politica else []
        base = getattr(settings, 'RESERVAS_URL', '') or ''
        if base:
            datos['enlace_reserva'] = f"{base.rstrip('/')}/emprendimientos/{emprendimiento.pk}/"
    elif hasattr(emprendimiento, 'informal'):
        datos['enlace_whatsapp'] = emprendimiento.informal.enlace_whatsapp
    return datos
