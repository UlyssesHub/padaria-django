import django.core.validators
import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):
    initial = True

    dependencies = [
        ("catalogo", "0001_initial"),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name="Pedido",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name="ID",
                    ),
                ),
                (
                    "tipo_entrega",
                    models.CharField(
                        choices=[
                            ("retirada", "Retirada na loja"),
                            ("entrega", "Entrega em domicílio"),
                        ],
                        default="retirada",
                        max_length=10,
                        verbose_name="como receber",
                    ),
                ),
                (
                    "agendado_para",
                    models.DateTimeField(
                        db_index=True, verbose_name="horário agendado"
                    ),
                ),
                (
                    "telefone",
                    models.CharField(max_length=20, verbose_name="telefone / WhatsApp"),
                ),
                (
                    "endereco",
                    models.CharField(
                        blank=True, max_length=200, verbose_name="endereço de entrega"
                    ),
                ),
                (
                    "forma_pagamento",
                    models.CharField(
                        choices=[
                            ("pix", "Pix"),
                            ("cartao", "Cartão"),
                            ("dinheiro", "Dinheiro"),
                        ],
                        default="pix",
                        max_length=10,
                        verbose_name="forma de pagamento",
                    ),
                ),
                (
                    "observacoes",
                    models.TextField(
                        blank=True, max_length=300, verbose_name="observações"
                    ),
                ),
                (
                    "status",
                    models.CharField(
                        choices=[
                            ("recebido", "Recebido"),
                            ("em_preparo", "Em preparo"),
                            ("pronto", "Pronto"),
                            ("concluido", "Concluído"),
                            ("cancelado", "Cancelado"),
                        ],
                        db_index=True,
                        default="recebido",
                        max_length=12,
                        verbose_name="status",
                    ),
                ),
                (
                    "subtotal",
                    models.DecimalField(
                        decimal_places=2,
                        default=0,
                        max_digits=8,
                        verbose_name="subtotal",
                    ),
                ),
                (
                    "taxa_entrega",
                    models.DecimalField(
                        decimal_places=2,
                        default=0,
                        max_digits=6,
                        verbose_name="taxa de entrega",
                    ),
                ),
                (
                    "total",
                    models.DecimalField(
                        decimal_places=2, default=0, max_digits=8, verbose_name="total"
                    ),
                ),
                (
                    "criado_em",
                    models.DateTimeField(auto_now_add=True, verbose_name="feito em"),
                ),
                (
                    "atualizado_em",
                    models.DateTimeField(auto_now=True, verbose_name="atualizado em"),
                ),
                (
                    "cliente",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.PROTECT,
                        related_name="pedidos",
                        to=settings.AUTH_USER_MODEL,
                        verbose_name="cliente",
                    ),
                ),
            ],
            options={
                "verbose_name": "pedido",
                "verbose_name_plural": "pedidos",
                "ordering": ["-criado_em"],
            },
        ),
        migrations.CreateModel(
            name="ItemPedido",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name="ID",
                    ),
                ),
                (
                    "nome_produto",
                    models.CharField(max_length=100, verbose_name="nome no pedido"),
                ),
                (
                    "preco_unitario",
                    models.DecimalField(
                        decimal_places=2, max_digits=7, verbose_name="preço unitário"
                    ),
                ),
                (
                    "quantidade",
                    models.PositiveSmallIntegerField(
                        validators=[django.core.validators.MinValueValidator(1)],
                        verbose_name="quantidade",
                    ),
                ),
                (
                    "produto",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.PROTECT,
                        related_name="itens_pedido",
                        to="catalogo.produto",
                        verbose_name="produto",
                    ),
                ),
                (
                    "pedido",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="itens",
                        to="pedidos.pedido",
                        verbose_name="pedido",
                    ),
                ),
            ],
            options={
                "verbose_name": "item do pedido",
                "verbose_name_plural": "itens do pedido",
            },
        ),
    ]
