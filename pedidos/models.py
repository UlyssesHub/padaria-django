from decimal import Decimal

from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models
from django.urls import reverse


class Pedido(models.Model):
    class TipoEntrega(models.TextChoices):
        RETIRADA = "retirada", "Retirada na loja"
        ENTREGA = "entrega", "Entrega em domicílio"

    class FormaPagamento(models.TextChoices):
        PIX = "pix", "Pix"
        CARTAO = "cartao", "Cartão"
        DINHEIRO = "dinheiro", "Dinheiro"

    class Status(models.TextChoices):
        RECEBIDO = "recebido", "Recebido"
        EM_PREPARO = "em_preparo", "Em preparo"
        PRONTO = "pronto", "Pronto"
        CONCLUIDO = "concluido", "Concluído"
        CANCELADO = "cancelado", "Cancelado"

    FLUXO = [Status.RECEBIDO, Status.EM_PREPARO, Status.PRONTO, Status.CONCLUIDO]

    cliente = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT,
                                related_name="pedidos", verbose_name="cliente")
    tipo_entrega = models.CharField("como receber", max_length=10,
                                    choices=TipoEntrega.choices,
                                    default=TipoEntrega.RETIRADA)
    agendado_para = models.DateTimeField("horário agendado", db_index=True)
    telefone = models.CharField("telefone / WhatsApp", max_length=20)
    endereco = models.CharField("endereço de entrega", max_length=200, blank=True)
    forma_pagamento = models.CharField("forma de pagamento", max_length=10,
                                       choices=FormaPagamento.choices,
                                       default=FormaPagamento.PIX)
    observacoes = models.TextField("observações", max_length=300, blank=True)
    status = models.CharField("status", max_length=12, choices=Status.choices,
                              default=Status.RECEBIDO, db_index=True)
    subtotal = models.DecimalField("subtotal", max_digits=8, decimal_places=2, default=0)
    taxa_entrega = models.DecimalField("taxa de entrega", max_digits=6,
                                       decimal_places=2, default=0)
    total = models.DecimalField("total", max_digits=8, decimal_places=2, default=0)
    criado_em = models.DateTimeField("feito em", auto_now_add=True)
    atualizado_em = models.DateTimeField("atualizado em", auto_now=True)

    class Meta:
        ordering = ["-criado_em"]
        verbose_name = "pedido"
        verbose_name_plural = "pedidos"

    def __str__(self):
        return f"Pedido {self.codigo}"

    def get_absolute_url(self):
        return reverse("pedidos:detalhe", args=[self.pk])

    @property
    def codigo(self):
        return f"#{self.pk:04d}" if self.pk else "#----"

    @property
    def e_entrega(self):
        return self.tipo_entrega == self.TipoEntrega.ENTREGA

    @property
    def em_andamento(self):
        return self.status in (self.Status.RECEBIDO, self.Status.EM_PREPARO,
                               self.Status.PRONTO)

    @property
    def pode_ser_cancelado_pelo_cliente(self):
        return self.status == self.Status.RECEBIDO

    @property
    def rotulo_status(self):
        if self.status == self.Status.PRONTO:
            return "Saiu para entrega" if self.e_entrega else "Pronto para retirada"
        if self.status == self.Status.CONCLUIDO:
            return "Entregue" if self.e_entrega else "Retirado"
        return self.get_status_display()

    @property
    def mensagem_status(self):
        mensagens = {
            self.Status.RECEBIDO: "A padaria recebeu o seu pedido e logo vai começar a prepará-lo.",
            self.Status.EM_PREPARO: "Estamos separando e embalando os seus itens.",
            self.Status.PRONTO: (
                "Seu pedido saiu para entrega. Em instantes ele chega!"
                if self.e_entrega else
                "Tudo pronto! Vá ao Balcão Expresso e informe o código do pedido."
            ),
            self.Status.CONCLUIDO: "Pedido finalizado. Bom apetite!",
            self.Status.CANCELADO: "Este pedido foi cancelado.",
        }
        return mensagens[self.status]

    def etapas(self):
        nomes = ["Recebido", "Em preparo",
                 "Saiu para entrega" if self.e_entrega else "Pronto para retirada",
                 "Entregue" if self.e_entrega else "Retirado"]
        atual = self.FLUXO.index(self.status) if self.status in self.FLUXO else -1
        return [{"nome": nome, "feita": i <= atual, "atual": i == atual}
                for i, nome in enumerate(nomes)]

    @property
    def proximo_status(self):
        if self.status in self.FLUXO and self.status != self.Status.CONCLUIDO:
            return self.FLUXO[self.FLUXO.index(self.status) + 1]
        return None

    @property
    def acao_proxima(self):
        acoes = {
            self.Status.RECEBIDO: "Iniciar preparo",
            self.Status.EM_PREPARO: "Saiu para entrega" if self.e_entrega else "Marcar como pronto",
            self.Status.PRONTO: "Confirmar entrega" if self.e_entrega else "Confirmar retirada",
        }
        return acoes.get(self.status)

    def avancar_status(self):
        if self.proximo_status is None:
            raise ValueError("Este pedido não pode mais avançar.")
        self.status = self.proximo_status
        self.save(update_fields=["status", "atualizado_em"])

    def cancelar(self):
        self.status = self.Status.CANCELADO
        self.save(update_fields=["status", "atualizado_em"])

    @staticmethod
    def calcular_taxa_entrega(subtotal, tipo_entrega):
        regras = settings.PADARIA
        if tipo_entrega != Pedido.TipoEntrega.ENTREGA:
            return Decimal("0.00")
        if subtotal >= regras["FRETE_GRATIS_A_PARTIR"]:
            return Decimal("0.00")
        return regras["TAXA_ENTREGA"]


class ItemPedido(models.Model):
    pedido = models.ForeignKey(Pedido, on_delete=models.CASCADE,
                               related_name="itens", verbose_name="pedido")
    produto = models.ForeignKey("catalogo.Produto", on_delete=models.PROTECT,
                                related_name="itens_pedido", verbose_name="produto")
    nome_produto = models.CharField("nome no pedido", max_length=100)
    preco_unitario = models.DecimalField("preço unitário", max_digits=7, decimal_places=2)
    quantidade = models.PositiveSmallIntegerField("quantidade",
                                                  validators=[MinValueValidator(1)])

    class Meta:
        verbose_name = "item do pedido"
        verbose_name_plural = "itens do pedido"

    def __str__(self):
        return f"{self.quantidade}× {self.nome_produto}"

    @property
    def subtotal(self):
        return self.preco_unitario * self.quantidade
