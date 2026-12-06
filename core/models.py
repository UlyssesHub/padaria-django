from django.db import models


class MensagemContato(models.Model):
    class Assunto(models.TextChoices):
        DUVIDA = "duvida", "Dúvida"
        ENCOMENDA = "encomenda", "Encomenda para festas e eventos"
        SUGESTAO = "sugestao", "Sugestão"
        RECLAMACAO = "reclamacao", "Reclamação"
        ELOGIO = "elogio", "Elogio"

    nome = models.CharField("nome", max_length=100)
    email = models.EmailField("e-mail")
    telefone = models.CharField("telefone", max_length=20, blank=True)
    assunto = models.CharField("assunto", max_length=12, choices=Assunto.choices,
                               default=Assunto.DUVIDA)
    mensagem = models.TextField("mensagem", max_length=2000)
    criada_em = models.DateTimeField("recebida em", auto_now_add=True)
    lida = models.BooleanField("lida", default=False)

    class Meta:
        ordering = ["lida", "-criada_em"]
        verbose_name = "mensagem de contato"
        verbose_name_plural = "mensagens de contato"

    def __str__(self):
        return f"{self.get_assunto_display()} — {self.nome}"
