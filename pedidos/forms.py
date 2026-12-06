from django import forms

from core.validators import normalizar_telefone

from .agenda import converter, opcoes_livres
from .models import Pedido


class FinalizarPedidoForm(forms.ModelForm):
    agendamento = forms.ChoiceField(
        label="Horário",
        error_messages={
            "required": "Escolha um horário para retirada ou entrega.",
            "invalid_choice": "Esse horário acabou de lotar. Escolha outro, por favor.",
        },
    )

    class Meta:
        model = Pedido
        fields = ["tipo_entrega", "telefone", "endereco", "forma_pagamento", "observacoes"]
        widgets = {
            "tipo_entrega": forms.RadioSelect,
            "forma_pagamento": forms.RadioSelect,
            "telefone": forms.TextInput(attrs={"placeholder": "(61) 99999-0000",
                                               "autocomplete": "tel"}),
            "endereco": forms.TextInput(attrs={"placeholder": "Quadra, bloco, apartamento ou rua e número",
                                               "autocomplete": "street-address"}),
            "observacoes": forms.Textarea(attrs={
                "rows": 3, "placeholder": "Ex.: pães bem assadinhos, interfone com defeito..."}),
        }

    def __init__(self, *args, agenda, **kwargs):
        super().__init__(*args, **kwargs)
        self.agenda = agenda
        self.fields["agendamento"].choices = opcoes_livres(agenda)

    def clean_telefone(self):
        return normalizar_telefone(self.cleaned_data["telefone"])

    def clean_agendamento(self):
        return converter(self.cleaned_data["agendamento"])

    def clean(self):
        dados = super().clean()
        if dados.get("tipo_entrega") == Pedido.TipoEntrega.ENTREGA:
            if not dados.get("endereco", "").strip():
                self.add_error("endereco", "Informe o endereço para a entrega.")
        else:
            dados["endereco"] = ""
        return dados
