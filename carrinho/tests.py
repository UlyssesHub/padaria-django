from decimal import Decimal

from django.test import TestCase
from django.urls import reverse

from catalogo.models import Categoria, Produto


class CarrinhoTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        categoria = Categoria.objects.create(nome="Pães", slug="paes")
        cls.pao = Produto.objects.create(categoria=categoria, nome="Pão francês", slug="pao",
                                         descricao="x", preco=Decimal("1.00"))
        cls.cafe = Produto.objects.create(categoria=categoria, nome="Café", slug="cafe",
                                          descricao="x", preco=Decimal("5.50"))
        cls.esgotado = Produto.objects.create(categoria=categoria, nome="Sonho", slug="sonho",
                                              descricao="x", preco=Decimal("6.90"),
                                              disponivel=False)

    def adicionar(self, produto, quantidade):
        return self.client.post(reverse("carrinho:adicionar", args=[produto.id]),
                                {"quantidade": quantidade})

    def test_adicionar_soma_as_quantidades(self):
        self.adicionar(self.pao, 3)
        self.adicionar(self.pao, 2)
        self.assertEqual(self.client.session["carrinho"], {str(self.pao.id): 5})

    def test_total_e_calculado_com_o_preco_do_banco(self):
        self.adicionar(self.pao, 10)
        self.adicionar(self.cafe, 2)
        resposta = self.client.get(reverse("carrinho:detalhe"))
        self.assertEqual(resposta.context["subtotal"], Decimal("21.00"))

    def test_atualizar_para_zero_remove_o_item(self):
        self.adicionar(self.pao, 3)
        self.client.post(reverse("carrinho:atualizar", args=[self.pao.id]), {"quantidade": 0})
        self.assertEqual(self.client.session["carrinho"], {})

    def test_remover_item(self):
        self.adicionar(self.cafe, 1)
        self.client.post(reverse("carrinho:remover", args=[self.cafe.id]))
        self.assertEqual(self.client.session["carrinho"], {})

    def test_produto_esgotado_nao_entra_no_carrinho(self):
        self.adicionar(self.esgotado, 1)
        self.assertNotIn(str(self.esgotado.id), self.client.session.get("carrinho", {}))

    def test_quantidade_invalida_e_recusada(self):
        self.adicionar(self.pao, 150)
        self.assertEqual(self.client.session.get("carrinho", {}), {})
