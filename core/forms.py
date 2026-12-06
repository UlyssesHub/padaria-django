from django import forms

from .models import MensagemContato
from .validators import normalizar_telefone


class ContatoForm(forms.ModelForm):
    class Meta:
        model = MensagemContato
        fields = ["nome", "email", "telefone", "assunto", "mensagem"]
        widgets = {
            "nome": forms.TextInput(attrs={"placeholder": "Seu nome", "autocomplete": "name"}),
            "email": forms.EmailInput(attrs={"placeholder": "voce@exemplo.com", "autocomplete": "email"}),
            "telefone": forms.TextInput(attrs={"placeholder": "(61) 99999-0000", "autocomplete": "tel"}),
            "mensagem": forms.Textarea(attrs={"rows": 5, "placeholder": "Escreva sua mensagem..."}),
        }
        help_texts = {"telefone": "Opcional — para respondermos pelo WhatsApp."}

    def clean_telefone(self):
        telefone = self.cleaned_data["telefone"]
        return normalizar_telefone(telefone) if telefone else ""
