from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse


class CadastroTests(TestCase):
    def dados(self, **extra):
        dados = {"first_name": "Lucas Almeida", "username": "lucas", "email": "lucas@exemplo.com",
                 "telefone": "61988887777", "password1": "Trigo#2026pao", "password2": "Trigo#2026pao"}
        dados.update(extra)
        return dados

    def test_cadastro_cria_usuario_com_perfil_e_ja_entra(self):
        resposta = self.client.post(reverse("contas:cadastro"), self.dados())
        self.assertRedirects(resposta, reverse("catalogo:lista"))
        usuario = User.objects.get(username="lucas")
        self.assertEqual(usuario.perfil.telefone, "(61) 98888-7777")
        self.assertEqual(int(self.client.session["_auth_user_id"]), usuario.pk)

    def test_email_repetido_e_recusado(self):
        User.objects.create_user("outro", email="lucas@exemplo.com", password="x")
        resposta = self.client.post(reverse("contas:cadastro"), self.dados())
        self.assertContains(resposta, "Já existe uma conta com este e-mail.")

    def test_volta_para_a_pagina_de_origem(self):
        destino = reverse("pedidos:finalizar")
        resposta = self.client.post(f"{reverse('contas:cadastro')}?next={destino}",
                                    self.dados(next=destino))
        self.assertRedirects(resposta, destino, target_status_code=302)
