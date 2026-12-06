from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.db.models import Avg, Count
from django.urls import reverse


class Categoria(models.Model):
    nome = models.CharField("nome", max_length=60, unique=True)
    slug = models.SlugField("slug", max_length=60, unique=True,
                            help_text="Parte da URL. Ex.: paes, doces-e-bolos")
    ordem = models.PositiveSmallIntegerField("ordem de exibição", default=0)

    class Meta:
        ordering = ["ordem", "nome"]
        verbose_name = "categoria"
        verbose_name_plural = "categorias"

    def __str__(self):
        return self.nome

    def get_absolute_url(self):
        return f"{reverse('catalogo:lista')}?categoria={self.slug}"


class ProdutoQuerySet(models.QuerySet):
    def disponiveis(self):
        return self.filter(disponivel=True)

    def com_avaliacoes(self):
        return self.annotate(
            nota_media=Avg("avaliacoes__nota"),
            total_avaliacoes=Count("avaliacoes"),
        )


class Produto(models.Model):
    categoria = models.ForeignKey(Categoria, on_delete=models.PROTECT,
                                  related_name="produtos", verbose_name="categoria")
    nome = models.CharField("nome", max_length=100)
    slug = models.SlugField("slug", max_length=110, unique=True)
    descricao = models.TextField("descrição")
    ingredientes = models.TextField("ingredientes e alergênicos", blank=True)
    preco = models.DecimalField("preço (R$)", max_digits=7, decimal_places=2,
                                validators=[MinValueValidator(0)])
    unidade = models.CharField("vendido por", max_length=30, default="unidade",
                               help_text="Ex.: unidade, fatia, pacote 500 g, copo 300 ml")
    imagem = models.ImageField("foto", upload_to="produtos/", blank=True)
    disponivel = models.BooleanField(
        "disponível hoje", default=True,
        help_text="Desmarque quando o produto esgotar: ele aparece como "
                  "'Esgotado' e não pode ser pedido.")
    destaque = models.BooleanField("destaque na página inicial", default=False)
    criado_em = models.DateTimeField("criado em", auto_now_add=True)
    atualizado_em = models.DateTimeField("atualizado em", auto_now=True)

    objects = ProdutoQuerySet.as_manager()

    class Meta:
        ordering = ["categoria__ordem", "nome"]
        verbose_name = "produto"
        verbose_name_plural = "produtos"

    def __str__(self):
        return self.nome

    def get_absolute_url(self):
        return reverse("catalogo:detalhe", args=[self.slug])

    @property
    def media_notas(self):
        if hasattr(self, "nota_media"):
            return self.nota_media
        return self.avaliacoes.aggregate(media=Avg("nota"))["media"]


class Avaliacao(models.Model):
    NOTAS = [(n, f"{n} estrela{'s' if n > 1 else ''}") for n in range(1, 6)]

    produto = models.ForeignKey(Produto, on_delete=models.CASCADE,
                                related_name="avaliacoes", verbose_name="produto")
    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
                                related_name="avaliacoes", verbose_name="cliente")
    nota = models.PositiveSmallIntegerField(
        "nota", choices=NOTAS,
        validators=[MinValueValidator(1), MaxValueValidator(5)])
    comentario = models.TextField("comentário", max_length=500, blank=True)
    data = models.DateTimeField("data", auto_now=True)

    class Meta:
        ordering = ["-data"]
        verbose_name = "avaliação"
        verbose_name_plural = "avaliações"
        constraints = [
            models.UniqueConstraint(fields=["produto", "usuario"],
                                    name="uma_avaliacao_por_cliente"),
        ]

    def __str__(self):
        return f"{self.produto} — {self.nota}/5 por {self.usuario}"
