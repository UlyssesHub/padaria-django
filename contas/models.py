from django.conf import settings
from django.db import models


class Perfil(models.Model):
    usuario = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
                                   related_name="perfil", verbose_name="usuário")
    telefone = models.CharField("telefone / WhatsApp", max_length=20, blank=True)
    endereco = models.CharField("endereço para entrega", max_length=200, blank=True)

    class Meta:
        verbose_name = "perfil"
        verbose_name_plural = "perfis"

    def __str__(self):
        return f"Perfil de {self.usuario}"

    @classmethod
    def do_usuario(cls, usuario):
        perfil, _ = cls.objects.get_or_create(usuario=usuario)
        return perfil
