"""Vistas públicas de emprendimientos: buscador con filtros, ficha pública y "Quiero descubrir"."""
from django.core.paginator import Paginator
from django.shortcuts import render

from .busqueda import POR_PAGINA, buscar
from .descubrir import recomendar
from .ficha import obtener_ficha
from .forms import FiltroBusquedaForm
from .forms_descubrir import DescubrirForm


def buscador(request):
    formulario = FiltroBusquedaForm(request.GET or None)
    filtros = formulario.filtros() if request.GET else {}
    resultados = buscar(**filtros)
    pagina = Paginator(resultados, POR_PAGINA).get_page(request.GET.get('pagina'))
    # Conserva los filtros al cambiar de página
    parametros = request.GET.copy()
    parametros.pop('pagina', None)
    return render(request, 'emprendimientos/buscar.html', {
        'form': formulario, 'pagina': pagina, 'total': pagina.paginator.count,
        'parametros': parametros.urlencode(),
    })


def ficha(request, pk):
    return render(request, 'emprendimientos/ficha.html', obtener_ficha(pk))


def descubrir(request):
    formulario = DescubrirForm(request.GET or None)
    recomendaciones = None
    if request.GET and formulario.is_valid():
        d = formulario.cleaned_data
        recomendaciones = recomendar(list(d['intereses']), comuna=d['comuna'], personas=d['personas'],
                                     presupuesto_max=d['presupuesto_max'])
    return render(request, 'emprendimientos/descubrir.html',
                  {'form': formulario, 'recomendaciones': recomendaciones})
