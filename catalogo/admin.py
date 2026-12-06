from django.contrib import admin
from django.utils.html import format_html

from .models import Avaliacao, Categoria, Produto


@admin.register(Categoria)
class CategoriaAdmin(admin.ModelAdmin):
    list_display = ["nome", "slug", "ordem"]
    list_editable = ["ordem"]
    prepopulated_fields = {"slug": ["nome"]}


@admin.register(Produto)
class ProdutoAdmin(admin.ModelAdmin):
    list_display = ["miniatura", "nome", "categoria", "preco", "disponivel", "destaque"]
    list_display_links = ["miniatura", "nome"]
    list_editable = ["preco", "disponivel", "destaque"]
    list_filter = ["categoria", "disponivel", "destaque"]
    search_fields = ["nome", "descricao", "ingredientes"]
    prepopulated_fields = {"slug": ["nome"]}
    readonly_fields = ["previa_da_foto", "criado_em", "atualizado_em"]
    fieldsets = [
        (None, {"fields": ["categoria", "nome", "slug", "descricao", "ingredientes"]}),
        ("Venda", {"fields": ["preco", "unidade", "disponivel", "destaque"]}),
        ("Foto", {"fields": ["imagem", "previa_da_foto"]}),
        ("Registro", {"fields": ["criado_em", "atualizado_em"], "classes": ["collapse"]}),
    ]

    @admin.display(description="foto")
    def miniatura(self, produto):
        if produto.imagem:
            return format_html('<img src="{}" style="width:56px;height:42px;'
                               'object-fit:cover;border-radius:6px">', produto.imagem.url)
        return "—"

    @admin.display(description="prévia")
    def previa_da_foto(self, produto):
        if produto.imagem:
            return format_html('<img src="{}" style="max-width:320px;border-radius:10px">',
                               produto.imagem.url)
        return "Nenhuma foto enviada."


@admin.register(Avaliacao)
class AvaliacaoAdmin(admin.ModelAdmin):
    list_display = ["produto", "usuario", "nota", "comentario", "data"]
    list_filter = ["nota", "produto__categoria", "produto"]
    search_fields = ["comentario", "produto__nome", "usuario__username"]
    readonly_fields = ["data"]
