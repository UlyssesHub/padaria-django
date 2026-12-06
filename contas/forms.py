from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

from core.validators import normalizar_telefone

from .models import Perfil


class CadastroForm(UserCreationForm):
    first_name = forms.CharField(label="Nome completo", max_length=150)
    email = forms.EmailField(label="E-mail")
    telefone = forms.CharField(label="Telefone / WhatsApp", max_length=20,
                               widget=forms.TextInput(attrs={"placeholder": "(61) 99999-0000"}))

    field_order = ["first_name", "username", "email", "telefone", "password1", "password2"]

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ["first_name", "username", "email"]
        help_texts = {"username": "Você vai usar este nome para entrar. Sem espaços."}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["password1"].help_text = "Pelo menos 8 caracteres, misturando letras e números."
        self.fields["password2"].help_text = ""

    def clean_email(self):
        email = self.cleaned_data["email"].lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("Já existe uma conta com este e-mail.")
        return email

    def clean_telefone(self):
        return normalizar_telefone(self.cleaned_data["telefone"])

    def save(self, commit=True):
        usuario = super().save(commit=commit)
        if commit:
            Perfil.objects.update_or_create(
                usuario=usuario, defaults={"telefone": self.cleaned_data["telefone"]})
        return usuario


class MinhaContaForm(forms.Form):
    nome = forms.CharField(label="Nome completo", max_length=150)
    email = forms.EmailField(label="E-mail")
    telefone = forms.CharField(label="Telefone / WhatsApp", max_length=20)
    endereco = forms.CharField(
        label="Endereço para entrega", max_length=200, required=False,
        widget=forms.TextInput(attrs={"placeholder": "Quadra, bloco, apartamento ou rua e número"}),
        help_text="Usado para preencher automaticamente os pedidos com entrega.")

    def clean_telefone(self):
        return normalizar_telefone(self.cleaned_data["telefone"])
