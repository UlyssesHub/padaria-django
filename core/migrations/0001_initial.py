from django.db import migrations, models


class Migration(migrations.Migration):
    initial = True

    dependencies = []

    operations = [
        migrations.CreateModel(
            name="MensagemContato",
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
                ("email", models.EmailField(max_length=254, verbose_name="e-mail")),
                (
                    "telefone",
                    models.CharField(
                        blank=True, max_length=20, verbose_name="telefone"
                    ),
                ),
                (
                    "assunto",
                    models.CharField(
                        choices=[
                            ("duvida", "Dúvida"),
                            ("encomenda", "Encomenda para festas e eventos"),
                            ("sugestao", "Sugestão"),
                            ("reclamacao", "Reclamação"),
                            ("elogio", "Elogio"),
                        ],
                        default="duvida",
                        max_length=12,
                        verbose_name="assunto",
                    ),
                ),
                (
                    "mensagem",
                    models.TextField(max_length=2000, verbose_name="mensagem"),
                ),
                (
                    "criada_em",
                    models.DateTimeField(auto_now_add=True, verbose_name="recebida em"),
                ),
                ("lida", models.BooleanField(default=False, verbose_name="lida")),
            ],
            options={
                "verbose_name": "mensagem de contato",
                "verbose_name_plural": "mensagens de contato",
                "ordering": ["lida", "-criada_em"],
            },
        ),
    ]
