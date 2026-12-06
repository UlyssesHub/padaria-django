from django import forms

from .carrinho import QUANTIDADE_MAXIMA


class QuantidadeForm(forms.Form):
    quantidade = forms.IntegerField(min_value=0, max_value=QUANTIDADE_MAXIMA, initial=1)
    proximo = forms.CharField(required=False)
