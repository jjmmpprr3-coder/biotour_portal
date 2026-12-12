"""Vistas públicas de emprendimientos: buscador con filtros."""
from django.core.paginator import Paginator
from django.shortcuts import render

from .busqueda import POR_PAGINA, buscar
from .forms import FiltroBusquedaForm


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
