from django.contrib import messages
from django.shortcuts import redirect, render

from catalogo.models import Avaliacao, Categoria, Produto
from pedidos.agenda import proximo_horario_livre

from .forms import ContatoForm


def home(request):
    contexto = {
        "destaques": (Produto.objects.disponiveis().filter(destaque=True)
                      .select_related("categoria").com_avaliacoes()
                      .order_by("categoria__ordem", "nome")[:4]),
        "categorias": Categoria.objects.all(),
        "depoimentos": (Avaliacao.objects.filter(nota__gte=4).exclude(comentario="")
                        .select_related("usuario", "produto")[:3]),
        "proximo_horario": proximo_horario_livre(),
    }
    return render(request, "core/home.html", contexto)


def contato(request):
    if request.method == "POST":
        form = ContatoForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Mensagem enviada! Respondemos em até 1 dia útil.")
            return redirect("core:contato")
    else:
        dados_iniciais = {}
        if request.user.is_authenticated:
            dados_iniciais = {"nome": request.user.get_full_name(),
                              "email": request.user.email}
        form = ContatoForm(initial=dados_iniciais)
    return render(request, "core/contato.html", {"form": form})
