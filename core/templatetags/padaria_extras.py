from decimal import Decimal, InvalidOperation

from django import template
from django.templatetags.static import static
from django.utils.html import format_html

register = template.Library()


@register.simple_tag
def icone(nome, classe=""):
    return format_html('<svg class="icone {}" aria-hidden="true"><use href="{}#{}"></use></svg>',
                       classe, static("img/icones.svg"), nome)


@register.filter
def brl(valor):
    try:
        valor = Decimal(valor)
    except (TypeError, ValueError, InvalidOperation):
        return ""
    texto = f"{valor:,.2f}"
    texto = texto.replace(",", "_").replace(".", ",").replace("_", ".")
    return f"R$ {texto}"


@register.filter
def primeiro_nome(usuario):
    nome = (usuario.first_name or usuario.username).split()
    return nome[0] if nome else ""


@register.inclusion_tag("partes/estrelas.html")
def estrelas(nota, tamanho="normal"):
    nota = float(nota or 0)
    lista = []
    for posicao in range(1, 6):
        if nota >= posicao - 0.25:
            lista.append("cheia")
        elif nota >= posicao - 0.75:
            lista.append("meia")
        else:
            lista.append("vazia")
    return {"lista": lista, "nota": nota, "tamanho": tamanho}
