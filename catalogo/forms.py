from django import forms

from .models import Avaliacao


class AvaliacaoForm(forms.ModelForm):
    class Meta:
        model = Avaliacao
        fields = ["nota", "comentario"]
        widgets = {
            "nota": forms.RadioSelect,
            "comentario": forms.Textarea(attrs={
                "rows": 3,
                "placeholder": "Conte o que achou: sabor, textura, se chegou quentinho...",
            }),
        }
        labels = {"nota": "Sua nota", "comentario": "Comentário (opcional)"}
