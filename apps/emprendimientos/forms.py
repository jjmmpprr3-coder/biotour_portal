"""Formulario de filtros del buscador público (HU-01)."""
from django import forms

from apps.afiliacion.models import Modalidad
from apps.catalogos.models import Categoria, Comuna, Interes


class FiltroBusquedaForm(forms.Form):
    q = forms.CharField(label='Buscar', required=False, max_length=80,
                        widget=forms.TextInput(attrs={'placeholder': 'Nombre o palabra clave'}))
    comuna = forms.ModelChoiceField(label='Comuna', queryset=Comuna.objects.filter(activa=True),
                                    required=False, empty_label='Todas las comunas')
    categoria = forms.ModelChoiceField(label='Categoría', queryset=Categoria.objects.all(),
                                       required=False, empty_label='Todas las categorías')
    intereses = forms.ModelMultipleChoiceField(label='Intereses', queryset=Interes.objects.all(),
                                               required=False, widget=forms.CheckboxSelectMultiple)
    reserva_en_linea = forms.BooleanField(label='Solo con reserva en línea', required=False)

    def filtros(self):
        """Devuelve los filtros limpios (o vacíos si el formulario no es válido)."""
        if not self.is_valid():
            return {}
        d = self.cleaned_data
        return {
            'q': d.get('q', '').strip(),
            'comuna': d.get('comuna'),
            'categoria': d.get('categoria'),
            'intereses': list(d.get('intereses') or []),
            'modalidad': Modalidad.FORMAL if d.get('reserva_en_linea') else None,
        }
