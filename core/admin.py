from django.contrib import admin

from .models import MensagemContato


@admin.register(MensagemContato)
class MensagemContatoAdmin(admin.ModelAdmin):
    list_display = ["nome", "assunto", "email", "telefone", "criada_em", "lida"]
    list_filter = ["lida", "assunto", "criada_em"]
    search_fields = ["nome", "email", "mensagem"]
    list_editable = ["lida"]
    readonly_fields = ["criada_em"]
    actions = ["marcar_como_lidas"]

    @admin.action(description="Marcar mensagens selecionadas como lidas")
    def marcar_como_lidas(self, request, queryset):
        atualizadas = queryset.update(lida=True)
        self.message_user(request, f"{atualizadas} mensagem(ns) marcada(s) como lida(s).")
