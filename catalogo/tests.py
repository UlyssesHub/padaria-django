from decimal import Decimal

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import Avaliacao, Categoria, Produto


class CardapioTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        paes = Categoria.objects.create(nome="Pães", slug="paes", ordem=1)
        doces = Categoria.objects.create(nome="Doces", slug="doces", ordem=2)
        cls.pao = Produto.objects.create(categoria=paes, nome="Pão francês", slug="pao-frances",
                                         descricao="Crocante", preco=Decimal("1.00"))
        cls.bolo = Produto.objects.create(categoria=doces, nome="Bolo de cenoura", slug="bolo",
                                          descricao="Fofinho", preco=Decimal("8.90"))
        cls.cliente = User.objects.create_user("ana", password="senha-forte-123")

    def test_cardapio_lista_os_produtos(self):
        resposta = self.client.get(reverse("catalogo:lista"))
        self.assertContains(resposta, "Pão francês")
        self.assertContains(resposta, "Bolo de cenoura")

    def test_filtro_por_categoria(self):
        resposta = self.client.get(reverse("catalogo:lista"), {"categoria": "doces"})
        self.assertContains(resposta, "Bolo de cenoura")
        self.assertNotContains(resposta, "Pão francês")

    def test_busca_ignora_acentos(self):
        resposta = self.client.get(reverse("catalogo:lista"), {"q": "pao"})
        self.assertContains(resposta, "Pão francês")
        self.assertNotContains(resposta, "Bolo de cenoura")

    def test_pagina_do_produto(self):
        resposta = self.client.get(self.pao.get_absolute_url())
        self.assertContains(resposta, "R$ 1,00")

    def test_avaliar_exige_login(self):
        url = reverse("catalogo:avaliar", args=[self.pao.slug])
        resposta = self.client.post(url, {"nota": 5})
        self.assertRedirects(resposta, f"{reverse('contas:entrar')}?next={url}")

    def test_cliente_avalia_e_pode_mudar_a_nota(self):
        self.client.force_login(self.cliente)
        url = reverse("catalogo:avaliar", args=[self.pao.slug])
        self.client.post(url, {"nota": 4, "comentario": "Bom"})
        self.client.post(url, {"nota": 5, "comentario": "Ótimo"})
        self.assertEqual(Avaliacao.objects.count(), 1)
        self.assertEqual(self.pao.media_notas, 5)
