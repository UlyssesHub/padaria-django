from datetime import datetime, time, timedelta
from decimal import Decimal

from django.conf import settings
from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from catalogo.models import Categoria, Produto

from .agenda import FORMATO, agenda_disponivel, opcoes_livres
from .models import ItemPedido, Pedido


def horario(dias=1, hora=9, minuto=0):
    dia = timezone.localdate() + timedelta(days=dias)
    return timezone.make_aware(datetime.combine(dia, time(hora, minuto)))


class BasePedidos(TestCase):
    @classmethod
    def setUpTestData(cls):
        categoria = Categoria.objects.create(nome="Pães", slug="paes")
        cls.pao = Produto.objects.create(categoria=categoria, nome="Pão francês", slug="pao",
                                         descricao="x", preco=Decimal("1.00"))
        cls.cliente = User.objects.create_user("ana", password="x", first_name="Ana")
        cls.outro = User.objects.create_user("joao", password="x")
        cls.maria = User.objects.create_user("maria", password="x", is_staff=True)

    def encher_carrinho(self, quantidade=10):
        self.client.post(reverse("carrinho:adicionar", args=[self.pao.id]),
                         {"quantidade": quantidade})

    def dados(self, **extra):
        dados = {"tipo_entrega": "retirada", "telefone": "61 99999-1234", "endereco": "",
                 "forma_pagamento": "pix", "agendamento": horario().strftime(FORMATO)}
        dados.update(extra)
        return dados

    def criar_pedido(self, cliente=None, quando=None, status=Pedido.Status.RECEBIDO, qtd=1):
        pedido = Pedido.objects.create(cliente=cliente or self.outro, telefone="(61) 3333-0000",
                                       agendado_para=quando or horario(), status=status)
        ItemPedido.objects.create(pedido=pedido, produto=self.pao, nome_produto="Pão francês",
                                  preco_unitario=Decimal("1.00"), quantidade=qtd)
        return pedido


class FinalizarPedidoTests(BasePedidos):
    def test_finalizar_exige_login(self):
        resposta = self.client.get(reverse("pedidos:finalizar"))
        self.assertRedirects(resposta, f"{reverse('contas:entrar')}?next={reverse('pedidos:finalizar')}")

    def test_pedido_de_retirada_e_criado_e_carrinho_esvaziado(self):
        self.client.force_login(self.cliente)
        self.encher_carrinho(10)
        resposta = self.client.post(reverse("pedidos:finalizar"), self.dados())

        pedido = Pedido.objects.get()
        self.assertRedirects(resposta, pedido.get_absolute_url())
        self.assertEqual(pedido.total, Decimal("10.00"))
        self.assertEqual(pedido.taxa_entrega, Decimal("0.00"))
        self.assertEqual(pedido.itens.get().quantidade, 10)
        self.assertEqual(pedido.telefone, "(61) 99999-1234")
        self.assertEqual(self.client.session["carrinho"], {})

    def test_entrega_exige_endereco(self):
        self.client.force_login(self.cliente)
        self.encher_carrinho()
        resposta = self.client.post(reverse("pedidos:finalizar"), self.dados(tipo_entrega="entrega"))
        self.assertContains(resposta, "Informe o endereço para a entrega.")
        self.assertFalse(Pedido.objects.exists())

    def test_entrega_cobra_taxa_abaixo_do_minimo(self):
        self.client.force_login(self.cliente)
        self.encher_carrinho(10)
        self.client.post(reverse("pedidos:finalizar"),
                         self.dados(tipo_entrega="entrega", endereco="SQS 308 Bloco C"))
        self.assertEqual(Pedido.objects.get().total, Decimal("16.00"))

    def test_regra_de_frete_gratis(self):
        calcular = Pedido.calcular_taxa_entrega
        entrega, retirada = Pedido.TipoEntrega.ENTREGA, Pedido.TipoEntrega.RETIRADA
        self.assertEqual(calcular(Decimal("30"), entrega), Decimal("6.00"))
        self.assertEqual(calcular(Decimal("60"), entrega), Decimal("0.00"))
        self.assertEqual(calcular(Decimal("30"), retirada), Decimal("0.00"))

    def test_carrinho_vazio_volta_para_o_cardapio(self):
        self.client.force_login(self.cliente)
        resposta = self.client.get(reverse("pedidos:finalizar"))
        self.assertRedirects(resposta, reverse("catalogo:lista"))


class AgendamentoTests(BasePedidos):
    def test_horario_lotado_fica_indisponivel_e_e_recusado(self):
        lotado = horario()
        for _ in range(settings.PADARIA["PEDIDOS_POR_HORARIO"]):
            self.criar_pedido(quando=lotado)

        valores_livres = [valor for valor, _ in opcoes_livres(agenda_disponivel())]
        self.assertNotIn(lotado.strftime(FORMATO), valores_livres)

        self.client.force_login(self.cliente)
        self.encher_carrinho()
        resposta = self.client.post(reverse("pedidos:finalizar"), self.dados())
        self.assertContains(resposta, "Esse horário acabou de lotar")
        self.assertEqual(Pedido.objects.filter(cliente=self.cliente).count(), 0)

    def test_pedido_cancelado_libera_a_vaga(self):
        quando = horario()
        for _ in range(settings.PADARIA["PEDIDOS_POR_HORARIO"]):
            self.criar_pedido(quando=quando)
        Pedido.objects.first().cancelar()
        valores_livres = [valor for valor, _ in opcoes_livres(agenda_disponivel())]
        self.assertIn(quando.strftime(FORMATO), valores_livres)

    def test_respeita_a_antecedencia_minima(self):
        agora = timezone.make_aware(datetime.combine(timezone.localdate(), time(10, 5)))
        primeiro = agenda_disponivel(agora)[0]["horarios"][0]
        self.assertEqual(primeiro["hora"], "11:00")

    def test_depois_do_ultimo_horario_a_agenda_comeca_amanha(self):
        agora = timezone.make_aware(datetime.combine(timezone.localdate(), time(21, 0)))
        self.assertEqual(agenda_disponivel(agora)[0]["nome"], "Amanhã")


class AcompanhamentoTests(BasePedidos):
    def test_cliente_nao_ve_pedido_de_outra_pessoa(self):
        pedido = self.criar_pedido(cliente=self.outro)
        self.client.force_login(self.cliente)
        resposta = self.client.get(pedido.get_absolute_url())
        self.assertEqual(resposta.status_code, 404)

    def test_cliente_so_cancela_pedido_ainda_nao_preparado(self):
        self.client.force_login(self.cliente)
        recebido = self.criar_pedido(cliente=self.cliente)
        em_preparo = self.criar_pedido(cliente=self.cliente, status=Pedido.Status.EM_PREPARO)
        self.client.post(reverse("pedidos:cancelar", args=[recebido.pk]))
        self.client.post(reverse("pedidos:cancelar", args=[em_preparo.pk]))
        recebido.refresh_from_db()
        em_preparo.refresh_from_db()
        self.assertEqual(recebido.status, Pedido.Status.CANCELADO)
        self.assertEqual(em_preparo.status, Pedido.Status.EM_PREPARO)

    def test_rotulos_mudam_conforme_o_tipo_de_entrega(self):
        pedido = Pedido(tipo_entrega=Pedido.TipoEntrega.ENTREGA, status=Pedido.Status.PRONTO)
        self.assertEqual(pedido.rotulo_status, "Saiu para entrega")
        self.assertEqual([etapa["feita"] for etapa in pedido.etapas()], [True, True, True, False])


class PainelTests(BasePedidos):
    def test_painel_e_exclusivo_da_equipe(self):
        resposta = self.client.get(reverse("pedidos:painel"))
        self.assertEqual(resposta.status_code, 302)
        self.client.force_login(self.cliente)
        resposta = self.client.get(reverse("pedidos:painel"))
        self.assertEqual(resposta.status_code, 403)

    def test_equipe_avanca_o_pedido_ate_concluir(self):
        pedido = self.criar_pedido()
        self.client.force_login(self.maria)
        url = reverse("pedidos:painel_avancar", args=[pedido.pk])
        sequencia = []
        for _ in range(4):
            self.client.post(url)
            pedido.refresh_from_db()
            sequencia.append(pedido.status)
        self.assertEqual(sequencia, ["em_preparo", "pronto", "concluido", "concluido"])

    def test_lista_de_producao_soma_os_itens_do_dia(self):
        self.criar_pedido(qtd=10)
        self.criar_pedido(qtd=5, status=Pedido.Status.PRONTO)
        self.criar_pedido(qtd=7, status=Pedido.Status.CANCELADO)
        self.client.force_login(self.maria)
        amanha = (timezone.localdate() + timedelta(days=1)).isoformat()
        resposta = self.client.get(reverse("pedidos:painel"), {"data": amanha})
        linha = resposta.context["producao"][0]
        self.assertEqual(linha["total"], 15)
        self.assertEqual(linha["pendente"], 10)
