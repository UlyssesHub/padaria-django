import django.core.validators
import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):
    initial = True

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name="Categoria",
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
                    "nome",
                    models.CharField(max_length=60, unique=True, verbose_name="nome"),
                ),
                (
                    "slug",
                    models.SlugField(
                        help_text="Parte da URL. Ex.: paes, doces-e-bolos",
                        max_length=60,
                        unique=True,
                        verbose_name="slug",
                    ),
                ),
                (
                    "ordem",
                    models.PositiveSmallIntegerField(
                        default=0, verbose_name="ordem de exibição"
                    ),
                ),
            ],
            options={
                "verbose_name": "categoria",
                "verbose_name_plural": "categorias",
                "ordering": ["ordem", "nome"],
            },
        ),
        migrations.CreateModel(
            name="Produto",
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
                ("nome", models.CharField(max_length=100, verbose_name="nome")),
                (
                    "slug",
                    models.SlugField(max_length=110, unique=True, verbose_name="slug"),
                ),
                ("descricao", models.TextField(verbose_name="descrição")),
                (
                    "ingredientes",
                    models.TextField(
                        blank=True, verbose_name="ingredientes e alergênicos"
                    ),
                ),
                (
                    "preco",
                    models.DecimalField(
                        decimal_places=2,
                        max_digits=7,
                        validators=[django.core.validators.MinValueValidator(0)],
                        verbose_name="preço (R$)",
                    ),
                ),
                (
                    "unidade",
                    models.CharField(
                        default="unidade",
                        help_text="Ex.: unidade, fatia, pacote 500 g, copo 300 ml",
                        max_length=30,
                        verbose_name="vendido por",
                    ),
                ),
                (
                    "imagem",
                    models.ImageField(
                        blank=True, upload_to="produtos/", verbose_name="foto"
                    ),
                ),
                (
                    "disponivel",
                    models.BooleanField(
                        default=True,
                        help_text="Desmarque quando o produto esgotar: ele aparece como 'Esgotado' e não pode ser pedido.",
                        verbose_name="disponível hoje",
                    ),
                ),
                (
                    "destaque",
                    models.BooleanField(
                        default=False, verbose_name="destaque na página inicial"
                    ),
                ),
                (
                    "criado_em",
                    models.DateTimeField(auto_now_add=True, verbose_name="criado em"),
                ),
                (
                    "atualizado_em",
                    models.DateTimeField(auto_now=True, verbose_name="atualizado em"),
                ),
                (
                    "categoria",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.PROTECT,
                        related_name="produtos",
                        to="catalogo.categoria",
                        verbose_name="categoria",
                    ),
                ),
            ],
            options={
                "verbose_name": "produto",
                "verbose_name_plural": "produtos",
                "ordering": ["categoria__ordem", "nome"],
            },
        ),
        migrations.CreateModel(
            name="Avaliacao",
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
                    "nota",
                    models.PositiveSmallIntegerField(
                        choices=[
                            (1, "1 estrela"),
                            (2, "2 estrelas"),
                            (3, "3 estrelas"),
                            (4, "4 estrelas"),
                            (5, "5 estrelas"),
                        ],
                        validators=[
                            django.core.validators.MinValueValidator(1),
                            django.core.validators.MaxValueValidator(5),
                        ],
                        verbose_name="nota",
                    ),
                ),
                (
                    "comentario",
                    models.TextField(
                        blank=True, max_length=500, verbose_name="comentário"
                    ),
                ),
                ("data", models.DateTimeField(auto_now=True, verbose_name="data")),
                (
                    "usuario",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="avaliacoes",
                        to=settings.AUTH_USER_MODEL,
                        verbose_name="cliente",
                    ),
                ),
                (
                    "produto",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="avaliacoes",
                        to="catalogo.produto",
                        verbose_name="produto",
                    ),
                ),
            ],
            options={
                "verbose_name": "avaliação",
                "verbose_name_plural": "avaliações",
                "ordering": ["-data"],
                "constraints": [
                    models.UniqueConstraint(
                        fields=("produto", "usuario"), name="uma_avaliacao_por_cliente"
                    )
                ],
            },
        ),
    ]
