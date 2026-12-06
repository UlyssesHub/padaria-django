import re

from django.core.exceptions import ValidationError


def normalizar_telefone(valor):
    digitos = re.sub(r"\D", "", valor or "")
    if digitos.startswith("55") and len(digitos) in (12, 13):
        digitos = digitos[2:]
    if len(digitos) not in (10, 11):
        raise ValidationError("Informe um telefone com DDD, por exemplo (61) 99999-0000.")
    ddd, numero = digitos[:2], digitos[2:]
    return f"({ddd}) {numero[:-4]}-{numero[-4:]}"
