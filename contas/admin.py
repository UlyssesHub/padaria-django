from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.models import User

from .models import Perfil


class PerfilInline(admin.StackedInline):
    model = Perfil
    can_delete = False
    verbose_name_plural = "telefone e endereço"


admin.site.unregister(User)


@admin.register(User)
class UsuarioAdmin(UserAdmin):
    inlines = [PerfilInline]
    list_display = ["username", "first_name", "email", "telefone", "is_staff", "date_joined"]
    list_select_related = ["perfil"]

    @admin.display(description="telefone")
    def telefone(self, usuario):
        perfil = getattr(usuario, "perfil", None)
        return perfil.telefone if perfil else "—"
