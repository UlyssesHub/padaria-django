from django.contrib.auth import views as auth_views
from django.urls import path

from . import views

app_name = "contas"

urlpatterns = [
    path("", views.minha_conta, name="minha_conta"),
    path("cadastro/", views.cadastro, name="cadastro"),
    path("entrar/", auth_views.LoginView.as_view(
        template_name="contas/entrar.html", redirect_authenticated_user=True), name="entrar"),
    path("sair/", auth_views.LogoutView.as_view(), name="sair"),
]
