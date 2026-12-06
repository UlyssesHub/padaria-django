from django.contrib import admin
from django.utils import timezone

from core.templatetags.padaria_extras import brl

from .models import ItemPedido, Pedido


class ItemPedidoInline(admin.TabularInline):
    model = ItemPedido
    extra = 0
    autocomplete_fields = ["produto"]
    fields = ["produto", "nome_produto", "preco_unitario", "quantidade", "subtotal_do_item"]
    readonly_fields = ["subtotal_do_item"]

    @admin.display(description="subtotal")
    def subtotal_do_item(self, item):
        return brl(item.subtotal) if item.pk else "—"


@admin.register(Pedido)
class PedidoAdmin(admin.ModelAdmin):
    list_display = ["codigo", "cliente", "tipo_entrega", "agendado_para", "status",
                    "forma_pagamento", "total"]
    list_filter = ["status", "tipo_entrega", "forma_pagamento", "agendado_para"]
    search_fields = ["=id", "cliente__username", "cliente__first_name", "telefone", "endereco"]
    date_hierarchy = "agendado_para"
    list_select_related = ["cliente"]
    inlines = [ItemPedidoInline]
    readonly_fields = ["criado_em", "atualizado_em"]
    fieldsets = [
        ("Cliente", {"fields": ["cliente", "telefone"]}),
        ("Entrega", {"fields": ["tipo_entrega", "agendado_para", "endereco", "observacoes"]}),
        ("Pagamento e status", {"fields": ["forma_pagamento", "status", "subtotal",
                                           "taxa_entrega", "total"]}),
        ("Registro", {"fields": ["criado_em", "atualizado_em"]}),
    ]
    actions = ["marcar_em_preparo", "marcar_pronto", "marcar_concluido"]

    @admin.display(description="código", ordering="id")
    def codigo(self, pedido):
        return pedido.codigo

    def _mudar_status(self, request, queryset, status):
        alterados = queryset.update(status=status, atualizado_em=timezone.now())
        self.message_user(request, f"{alterados} pedido(s) atualizado(s).")

    @admin.action(description="Mudar status para: Em preparo")
    def marcar_em_preparo(self, request, queryset):
        self._mudar_status(request, queryset, Pedido.Status.EM_PREPARO)

    @admin.action(description="Mudar status para: Pronto")
    def marcar_pronto(self, request, queryset):
        self._mudar_status(request, queryset, Pedido.Status.PRONTO)

    @admin.action(description="Mudar status para: Concluído")
    def marcar_concluido(self, request, queryset):
        self._mudar_status(request, queryset, Pedido.Status.CONCLUIDO)
