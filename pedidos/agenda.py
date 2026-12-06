from datetime import datetime, time, timedelta

from django.conf import settings
from django.db.models import Count
from django.utils import timezone

FORMATO = "%Y-%m-%dT%H:%M"
DIAS_DA_SEMANA = ["Segunda", "Terça", "Quarta", "Quinta", "Sexta", "Sábado", "Domingo"]


def _regra(nome):
    return settings.PADARIA[nome]


def horarios_do_dia(dia):
    fuso = timezone.get_current_timezone()
    atual = datetime.combine(dia, _regra("PRIMEIRO_HORARIO"), tzinfo=fuso)
    ultimo = datetime.combine(dia, _regra("ULTIMO_HORARIO"), tzinfo=fuso)
    passo = timedelta(minutes=_regra("INTERVALO_MINUTOS"))
    horarios = []
    while atual <= ultimo:
        horarios.append(atual)
        atual += passo
    return horarios


def ocupacao(inicio, fim):
    from .models import Pedido

    linhas = (Pedido.objects
              .filter(agendado_para__gte=inicio, agendado_para__lt=fim)
              .exclude(status=Pedido.Status.CANCELADO)
              .values("agendado_para")
              .annotate(quantidade=Count("id")))
    return {linha["agendado_para"]: linha["quantidade"] for linha in linhas}


def nome_do_dia(dia, hoje):
    if dia == hoje:
        return "Hoje"
    if dia == hoje + timedelta(days=1):
        return "Amanhã"
    return DIAS_DA_SEMANA[dia.weekday()]


def agenda_disponivel(agora=None):
    agora = timezone.localtime(agora)
    hoje = agora.date()
    mais_cedo_possivel = agora + timedelta(minutes=_regra("ANTECEDENCIA_MINUTOS"))
    capacidade = _regra("PEDIDOS_POR_HORARIO")

    dias = [hoje + timedelta(days=n) for n in range(_regra("DIAS_AGENDAMENTO"))]
    fuso = timezone.get_current_timezone()
    inicio = datetime.combine(dias[0], time.min, tzinfo=fuso)
    fim = datetime.combine(dias[-1] + timedelta(days=1), time.min, tzinfo=fuso)
    ocupados = ocupacao(inicio, fim)

    agenda = []
    for dia in dias:
        horarios = []
        for horario in horarios_do_dia(dia):
            if horario < mais_cedo_possivel:
                continue
            vagas = max(capacidade - ocupados.get(horario, 0), 0)
            horarios.append({
                "valor": horario.strftime(FORMATO),
                "hora": horario.strftime("%H:%M"),
                "vagas": vagas,
                "lotado": vagas == 0,
            })
        if horarios:
            agenda.append({"data": dia, "nome": nome_do_dia(dia, hoje),
                           "horarios": horarios})
    return agenda


def opcoes_livres(agenda):
    return [(h["valor"], f"{dia['nome']} às {h['hora']}")
            for dia in agenda for h in dia["horarios"] if not h["lotado"]]


def proximo_horario_livre(agora=None):
    for dia in agenda_disponivel(agora):
        for horario in dia["horarios"]:
            if not horario["lotado"]:
                return {"dia": dia["nome"], "hora": horario["hora"]}
    return None


def converter(valor):
    return timezone.make_aware(datetime.strptime(valor, FORMATO))
