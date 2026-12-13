"""Formulario de "Quiero descubrir" (HU-04)."""
from django import forms

from apps.catalogos.models import Comuna, Interes


class DescubrirForm(forms.Form):
    personas = forms.IntegerField(label='¿Cuántas personas viajan?', min_value=1, max_value=30, initial=2)
    intereses = forms.ModelMultipleChoiceField(label='¿Qué les gusta?', queryset=Interes.objects.all(),
                                               widget=forms.CheckboxSelectMultiple,
                                               error_messages={'required': 'Elige al menos un interés.'})
    presupuesto_max = forms.IntegerField(label='Presupuesto máximo por noche (CLP, opcional)', required=False,
                                         min_value=0, max_value=5_000_000,
                                         widget=forms.NumberInput(attrs={'placeholder': 'Ej.: 60000', 'step': 5000}))
    comuna = forms.ModelChoiceField(label='¿Alguna comuna en especial?', queryset=Comuna.objects.filter(activa=True),
                                    required=False, empty_label='Cualquiera')
