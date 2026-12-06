from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from django.utils.http import url_has_allowed_host_and_scheme

from .forms import CadastroForm, MinhaContaForm
from .models import Perfil


def cadastro(request):
    if request.user.is_authenticated:
        return redirect("catalogo:lista")

    proximo = request.POST.get("next") or request.GET.get("next", "")
    if request.method == "POST":
        form = CadastroForm(request.POST)
        if form.is_valid():
            usuario = form.save()
            login(request, usuario)
            messages.success(request, f"Boas-vindas, {usuario.first_name}! Sua conta foi criada.")
            if proximo and url_has_allowed_host_and_scheme(proximo, {request.get_host()}):
                return redirect(proximo)
            return redirect("catalogo:lista")
    else:
        form = CadastroForm()
    return render(request, "contas/cadastro.html", {"form": form, "proximo": proximo})


@login_required
def minha_conta(request):
    usuario = request.user
    perfil = Perfil.do_usuario(usuario)
    if request.method == "POST":
        form = MinhaContaForm(request.POST)
        if form.is_valid():
            usuario.first_name = form.cleaned_data["nome"]
            usuario.email = form.cleaned_data["email"]
            usuario.save(update_fields=["first_name", "email"])
            perfil.telefone = form.cleaned_data["telefone"]
            perfil.endereco = form.cleaned_data["endereco"]
            perfil.save()
            messages.success(request, "Dados atualizados.")
            return redirect("contas:minha_conta")
    else:
        form = MinhaContaForm(initial={
            "nome": usuario.get_full_name() or usuario.username,
            "email": usuario.email,
            "telefone": perfil.telefone,
            "endereco": perfil.endereco,
        })
    return render(request, "contas/minha_conta.html", {
        "form": form,
        "ultimos_pedidos": usuario.pedidos.all()[:3],
    })
