from datetime import date, datetime, time, timedelta
from functools import wraps

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.db.models import Q, Sum
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.http import require_POST

from carrinho.carrinho import Carrinho
from contas.models import Perfil

from .agenda import agenda_disponivel
from .forms import FinalizarPedidoForm
from .models import ItemPedido, Pedido

Status = Pedido.Status


@login_required
def finalizar(request):
    carrinho = Carrinho(request)
    if len(carrinho) == 0:
        messages.info(request, "Seu carrinho está vazio. Escolha seus produtos no cardápio.")
        return redirect("catalogo:lista")

    esgotados = carrinho.indisponiveis()
    if esgotados:
        nomes = ", ".join(produto.nome for produto in esgotados)
        messages.error(request, f"Estes produtos esgotaram: {nomes}. Remova-os para continuar.")
        return redirect("carrinho:detalhe")

    perfil = Perfil.do_usuario(request.user)
    agenda = agenda_disponivel()

    if request.method == "POST":
        form = FinalizarPedidoForm(request.POST, agenda=agenda)
        if form.is_valid():
            pedido = registrar_pedido(form, request.user, carrinho, perfil)
            messages.success(request, f"Pedido {pedido.codigo} confirmado! "
                                      "Acompanhe o andamento por esta página.")
            return redirect(pedido)
    else:
        form = FinalizarPedidoForm(agenda=agenda, initial={
            "telefone": perfil.telefone,
            "endereco": perfil.endereco,
        })

    subtotal = carrinho.total
    contexto = {
        "form": form,
        "agenda": agenda,
        "carrinho": carrinho,
        "subtotal": subtotal,
        "taxa_se_entrega": Pedido.calcular_taxa_entrega(subtotal, Pedido.TipoEntrega.ENTREGA),
    }
    return render(request, "pedidos/finalizar.html", contexto)


@transaction.atomic
def registrar_pedido(form, usuario, carrinho, perfil):
    pedido = form.save(commit=False)
    pedido.cliente = usuario
    pedido.agendado_para = form.cleaned_data["agendamento"]
    pedido.subtotal = carrinho.total
    pedido.taxa_entrega = Pedido.calcular_taxa_entrega(pedido.subtotal, pedido.tipo_entrega)
    pedido.total = pedido.subtotal + pedido.taxa_entrega
    pedido.save()

    ItemPedido.objects.bulk_create([
        ItemPedido(pedido=pedido, produto=item.produto, nome_produto=item.produto.nome,
                   preco_unitario=item.produto.preco, quantidade=item.quantidade)
        for item in carrinho
    ])

    perfil.telefone = pedido.telefone
    if pedido.endereco:
        perfil.endereco = pedido.endereco
    perfil.save()

    carrinho.limpar()
    return pedido


@login_required
def meus_pedidos(request):
    pedidos = request.user.pedidos.prefetch_related("itens")
    contexto = {
        "em_andamento": [p for p in pedidos if p.em_andamento],
        "anteriores": [p for p in pedidos if not p.em_andamento],
    }
    return render(request, "pedidos/meus_pedidos.html", contexto)


@login_required
def detalhe(request, pk):
    pedido = get_object_or_404(Pedido.objects.prefetch_related("itens__produto"),
                               pk=pk, cliente=request.user)
    return render(request, "pedidos/detalhe.html", {"pedido": pedido})


@login_required
@require_POST
def cancelar(request, pk):
    pedido = get_object_or_404(Pedido, pk=pk, cliente=request.user)
    if pedido.pode_ser_cancelado_pelo_cliente:
        pedido.cancelar()
        messages.info(request, f"Pedido {pedido.codigo} cancelado.")
    else:
        messages.error(request, "Este pedido já está em preparo. "
                                "Para cancelar, ligue para a padaria.")
    return redirect(pedido)


def somente_equipe(view):
    @wraps(view)
    def verificar(request, *args, **kwargs):
        if not request.user.is_staff:
            raise PermissionDenied
        return view(request, *args, **kwargs)
    return login_required(verificar)


def _limites_do_dia(dia):
    inicio = datetime.combine(dia, time.min, tzinfo=timezone.get_current_timezone())
    return inicio, inicio + timedelta(days=1)


@somente_equipe
def painel(request):
    hoje = timezone.localdate()
    try:
        dia = date.fromisoformat(request.GET.get("data", ""))
    except ValueError:
        dia = hoje
    inicio, fim = _limites_do_dia(dia)

    pedidos = list(Pedido.objects
                   .filter(agendado_para__gte=inicio, agendado_para__lt=fim)
                   .select_related("cliente").prefetch_related("itens")
                   .order_by("agendado_para"))
    ativos = [p for p in pedidos if p.status != Status.CANCELADO]

    colunas = [
        {"status": status, "titulo": titulo,
         "pedidos": [p for p in pedidos if p.status == status]}
        for status, titulo in [(Status.RECEBIDO, "Recebidos"),
                               (Status.EM_PREPARO, "Em preparo"),
                               (Status.PRONTO, "Prontos / em entrega")]
    ]

    producao = (ItemPedido.objects
                .filter(pedido__agendado_para__gte=inicio, pedido__agendado_para__lt=fim)
                .exclude(pedido__status=Status.CANCELADO)
                .values("produto__nome", "produto__unidade")
                .annotate(total=Sum("quantidade"),
                          pendente=Sum("quantidade", filter=Q(
                              pedido__status__in=[Status.RECEBIDO, Status.EM_PREPARO])))
                .order_by("-total", "produto__nome"))

    contexto = {
        "dia": dia,
        "hoje": hoje,
        "dia_anterior": dia - timedelta(days=1),
        "dia_seguinte": dia + timedelta(days=1),
        "colunas": colunas,
        "finalizados": [p for p in pedidos if p.status in (Status.CONCLUIDO, Status.CANCELADO)],
        "producao": producao,
        "resumo": {
            "pedidos": len(ativos),
            "retiradas": sum(1 for p in ativos if not p.e_entrega),
            "entregas": sum(1 for p in ativos if p.e_entrega),
            "faturamento": sum((p.total for p in ativos), 0),
        },
    }
    return render(request, "pedidos/painel.html", contexto)


def _voltar_ao_painel(pedido):
    dia = timezone.localtime(pedido.agendado_para).date()
    return redirect(f"{reverse('pedidos:painel')}?data={dia.isoformat()}")


@somente_equipe
@require_POST
def painel_avancar(request, pk):
    pedido = get_object_or_404(Pedido, pk=pk)
    if pedido.proximo_status:
        pedido.avancar_status()
        messages.success(request, f"Pedido {pedido.codigo}: {pedido.rotulo_status.lower()}.")
    return _voltar_ao_painel(pedido)


@somente_equipe
@require_POST
def painel_cancelar(request, pk):
    pedido = get_object_or_404(Pedido, pk=pk)
    if pedido.em_andamento:
        pedido.cancelar()
        messages.info(request, f"Pedido {pedido.codigo} cancelado.")
    return _voltar_ao_painel(pedido)
