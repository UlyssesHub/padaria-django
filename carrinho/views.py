from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from catalogo.models import Produto
from pedidos.models import Pedido

from .carrinho import Carrinho
from .forms import QuantidadeForm


def _voltar(request, form, padrao="carrinho:detalhe"):
    proximo = form.cleaned_data.get("proximo") if form.is_valid() else None
    if proximo and url_has_allowed_host_and_scheme(proximo, allowed_hosts={request.get_host()}):
        return redirect(proximo)
    return redirect(padrao)


def detalhe(request):
    carrinho = Carrinho(request)
    subtotal = carrinho.total
    contexto = {
        "carrinho": carrinho,
        "subtotal": subtotal,
        "taxa_entrega": Pedido.calcular_taxa_entrega(subtotal, Pedido.TipoEntrega.ENTREGA),
    }
    return render(request, "carrinho/detalhe.html", contexto)


@require_POST
def adicionar(request, produto_id):
    produto = get_object_or_404(Produto, id=produto_id)
    form = QuantidadeForm(request.POST)
    if not produto.disponivel:
        messages.error(request, f"{produto.nome} esgotou por hoje. Que tal outro produto?")
        return _voltar(request, form)
    if not form.is_valid() or form.cleaned_data["quantidade"] < 1:
        messages.error(request, "Escolha uma quantidade entre 1 e 99.")
        return _voltar(request, form)
    quantidade = form.cleaned_data["quantidade"]
    carrinho = Carrinho(request)
    carrinho.adicionar(produto, quantidade)
    messages.success(request, f"{quantidade}× {produto.nome} no carrinho.")
    return _voltar(request, form)


@require_POST
def atualizar(request, produto_id):
    produto = get_object_or_404(Produto, id=produto_id)
    form = QuantidadeForm(request.POST)
    if form.is_valid():
        Carrinho(request).definir(produto, form.cleaned_data["quantidade"])
    else:
        messages.error(request, "Quantidade inválida.")
    return redirect("carrinho:detalhe")


@require_POST
def remover(request, produto_id):
    produto = get_object_or_404(Produto, id=produto_id)
    Carrinho(request).remover(produto)
    messages.info(request, f"{produto.nome} saiu do carrinho.")
    return redirect("carrinho:detalhe")
