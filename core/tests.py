from decimal import Decimal

from django.core.exceptions import ValidationError
from django.test import SimpleTestCase, TestCase
from django.urls import reverse

from .models import MensagemContato
from .templatetags.padaria_extras import brl
from .validators import normalizar_telefone


class UtilitariosTests(SimpleTestCase):
    def test_formato_de_moeda(self):
        self.assertEqual(brl(Decimal("1234.5")), "R$ 1.234,50")
        self.assertEqual(brl(1), "R$ 1,00")

    def test_telefone_e_normalizado(self):
        self.assertEqual(normalizar_telefone("61999991234"), "(61) 99999-1234")
        self.assertEqual(normalizar_telefone("+55 (61) 3333-0000"), "(61) 3333-0000")
        with self.assertRaises(ValidationError):
            normalizar_telefone("1234")


class PaginasTests(TestCase):
    def test_pagina_inicial(self):
        resposta = self.client.get(reverse("core:home"))
        self.assertContains(resposta, "sem fila")

    def test_fale_conosco_salva_a_mensagem(self):
        resposta = self.client.post(reverse("core:contato"), {
            "nome": "Paula", "email": "paula@exemplo.com", "assunto": "encomenda",
            "mensagem": "Quero 100 pães de queijo para sábado."})
        self.assertRedirects(resposta, reverse("core:contato"))
        self.assertEqual(MensagemContato.objects.get().assunto, "encomenda")
