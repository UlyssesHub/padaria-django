import unicodedata

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Avg, Count
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import AvaliacaoForm
from .models import Categoria, Produto


def _sem_acentos(texto):
    normalizado = unicodedata.normalize("NFKD", texto.lower())
    return "".join(c for c in normalizado if not unicodedata.combining(c))


def lista(request):
    produtos = (Produto.objects.select_related("categoria").com_avaliacoes()
                .order_by("-disponivel", "categoria__ordem", "nome"))

    categoria_atual = None
    slug = request.GET.get("categoria")
    if slug:
        categoria_atual = get_object_or_404(Categoria, slug=slug)
        produtos = produtos.filter(categoria=categoria_atual)

    busca = request.GET.get("q", "").strip()
    if busca:
        termo = _sem_acentos(busca)
        produtos = [p for p in produtos
                    if termo in _sem_acentos(f"{p.nome} {p.descricao} {p.ingredientes}")]

    contexto = {
        "produtos": produtos,
        "categorias": (Categoria.objects.annotate(quantidade=Count("produtos"))
                       .order_by("ordem", "nome")),
        "categoria_atual": categoria_atual,
        "busca": busca,
    }
    return render(request, "catalogo/lista.html", contexto)


def detalhe(request, slug):
    produto = get_object_or_404(Produto.objects.select_related("categoria"), slug=slug)
    resumo = produto.avaliacoes.aggregate(media=Avg("nota"), total=Count("id"))

    minha_avaliacao = None
    form = None
    if request.user.is_authenticated:
        minha_avaliacao = produto.avaliacoes.filter(usuario=request.user).first()
        form = AvaliacaoForm(instance=minha_avaliacao)

    contexto = {
        "produto": produto,
        "resumo": resumo,
        "avaliacoes": produto.avaliacoes.select_related("usuario")[:8],
        "minha_avaliacao": minha_avaliacao,
        "form": form,
        "relacionados": (Produto.objects.disponiveis().com_avaliacoes()
                         .filter(categoria=produto.categoria)
                         .exclude(pk=produto.pk).select_related("categoria")
                         .order_by("nome")[:4]),
    }
    return render(request, "catalogo/detalhe.html", contexto)


@login_required
@require_POST
def avaliar(request, slug):
    produto = get_object_or_404(Produto, slug=slug)
    existente = produto.avaliacoes.filter(usuario=request.user).first()
    form = AvaliacaoForm(request.POST, instance=existente)
    if form.is_valid():
        avaliacao = form.save(commit=False)
        avaliacao.produto = produto
        avaliacao.usuario = request.user
        avaliacao.save()
        messages.success(request, "Obrigado pela avaliação! Ela ajuda a padaria a melhorar.")
    else:
        messages.error(request, "Escolha uma nota de 1 a 5 estrelas.")
    return redirect(f"{produto.get_absolute_url()}#avaliacoes")
