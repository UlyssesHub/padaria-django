from datetime import datetime, timedelta
from decimal import Decimal
from pathlib import Path

from django.conf import settings
from django.contrib.auth.models import User
from django.core.files import File
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from catalogo.models import Avaliacao, Categoria, Produto
from contas.models import Perfil
from pedidos.models import ItemPedido, Pedido

PASTA_IMAGENS = Path(__file__).resolve().parents[2] / "dados_iniciais" / "imagens"

CATEGORIAS = [
    ("Pães", "paes", 1),
    ("Doces e bolos", "doces-e-bolos", 2),
    ("Salgados", "salgados", 3),
    ("Bebidas", "bebidas", 4),
]

PRODUTOS = [
    ("paes", "Pão francês", "pao-frances", "1.00", "unidade", True,
     "O clássico da casa: casca fina e crocante, miolo leve e aquela pestana dourada. "
     "Sai do forno várias vezes ao dia.",
     "Farinha de trigo, água, fermento, sal e açúcar. Contém glúten."),
    ("paes", "Baguete tradicional", "baguete-tradicional", "8.50", "unidade (250 g)", False,
     "Fermentação longa de 18 horas, casca bem crocante e miolo aerado. "
     "Perfeita para bruschettas e sanduíches.",
     "Farinha de trigo, água, fermento natural e sal. Contém glúten."),
    ("paes", "Pão de forma integral", "pao-de-forma-integral", "12.90", "pacote 500 g", False,
     "Feito com farinha integral, aveia e sementes de girassol e linhaça. Fatiado na hora.",
     "Farinha de trigo integral, farinha de trigo, aveia, sementes de girassol e linhaça, "
     "mel, fermento e sal. Contém glúten. Pode conter traços de castanhas."),
    ("doces-e-bolos", "Croissant de manteiga", "croissant-de-manteiga", "7.50", "unidade", True,
     "Massa folhada laminada à mão com manteiga de verdade: 27 camadas crocantes por fora "
     "e macias por dentro.",
     "Farinha de trigo, manteiga, leite, açúcar, ovos, fermento e sal. "
     "Contém glúten, lactose e ovos."),
    ("doces-e-bolos", "Sonho de creme", "sonho-de-creme", "6.90", "unidade", False,
     "Massa fofinha, recheio generoso de creme de baunilha e açúcar polvilhado por cima.",
     "Farinha de trigo, leite, ovos, açúcar, manteiga, baunilha e fermento. "
     "Contém glúten, lactose e ovos."),
    ("doces-e-bolos", "Bolo de cenoura com chocolate", "bolo-de-cenoura-com-chocolate",
     "8.90", "fatia", True,
     "Bolo de cenoura fofinho com cobertura cremosa de chocolate meio amargo e granulado. "
     "Inteiro sob encomenda.",
     "Cenoura, farinha de trigo, ovos, açúcar, óleo, chocolate meio amargo, leite e "
     "manteiga. Contém glúten, lactose e ovos."),
    ("doces-e-bolos", "Torta de limão", "torta-de-limao", "9.90", "fatia", False,
     "Base amanteigada, creme de limão bem azedinho e suspiro maçaricado na hora.",
     "Farinha de trigo, manteiga, leite condensado, limão, ovos e açúcar. "
     "Contém glúten, lactose e ovos."),
    ("salgados", "Pão de queijo", "pao-de-queijo", "3.50", "unidade", True,
     "Receita mineira com polvilho azedo e queijo canastra. Crocante por fora, "
     "elástico por dentro.",
     "Polvilho azedo, queijo canastra, leite, ovos, óleo e sal. "
     "Sem glúten. Contém lactose e ovos."),
    ("salgados", "Coxinha de frango", "coxinha-de-frango", "7.00", "unidade", False,
     "Massa de batata com recheio de frango desfiado e requeijão cremoso. Frita na hora.",
     "Farinha de trigo, batata, frango, requeijão, cebola, alho, farinha de rosca. "
     "Contém glúten e lactose."),
    ("bebidas", "Café expresso", "cafe-expresso", "5.50", "xícara 60 ml", False,
     "Grãos 100% arábica do cerrado mineiro, torra média, extraído na hora.",
     "Café arábica."),
    ("bebidas", "Cappuccino", "cappuccino", "9.00", "xícara 180 ml", False,
     "Expresso com leite vaporizado, espuma cremosa e um toque de canela.",
     "Café, leite integral e canela. Contém lactose."),
    ("bebidas", "Suco de laranja natural", "suco-de-laranja-natural", "8.50", "copo 300 ml", False,
     "Laranja-pera espremida na hora, sem açúcar e sem água.",
     "Laranja-pera."),
]

CLIENTES = [
    ("ana", "Ana Beatriz Souza", "ana@exemplo.com", "(61) 99812-3456",
     "SQS 308, Bloco C, apto 201 — Asa Sul"),
    ("joao", "João Pedro Lima", "joao@exemplo.com", "(61) 99654-7788",
     "SQS 105, Bloco F, apto 504 — Asa Sul"),
    ("carla", "Carla Mendes", "carla@exemplo.com", "(61) 98123-4400",
     "CLS 102, Bloco A, sala 12 — Asa Sul"),
    ("rafael", "Rafael Torres", "rafael@exemplo.com", "(61) 99300-1122",
     "SQS 110, Bloco D, apto 302 — Asa Sul"),
]

AVALIACOES = [
    ("pao-frances", "ana", 5, "Chegou quentinho e crocante. Agendei para as 7h e não peguei fila nenhuma!"),
    ("pao-frances", "joao", 5, "O melhor pão francês da quadra. A pestana é perfeita."),
    ("pao-frances", "carla", 4, "Muito bom. Às vezes sai um pouco mais claro do que eu gosto."),
    ("croissant-de-manteiga", "carla", 5, "Croissant de verdade, folhado e amanteigado. Vale cada centavo."),
    ("croissant-de-manteiga", "rafael", 4, "Excelente com o cappuccino."),
    ("pao-de-queijo", "joao", 5, "Crocante por fora e puxa-puxa por dentro, igualzinho ao de Minas."),
    ("pao-de-queijo", "ana", 4, ""),
    ("bolo-de-cenoura-com-chocolate", "rafael", 5, "Cobertura generosa e massa fofinha. Pedi o inteiro para o aniversário."),
    ("coxinha-de-frango", "rafael", 4, "Recheio caprichado. Poderia vir um pouco mais quente na entrega."),
    ("cappuccino", "ana", 5, "Cremoso na medida certa."),
    ("sonho-de-creme", "joao", 3, "Gostoso, mas achei o creme meio doce demais."),
    ("baguete-tradicional", "carla", 5, ""),
]

PEDIDOS = [
    ("ana", -240, "retirada", "pix", "", [("pao-frances", 10), ("pao-de-queijo", 6)]),
    ("joao", -180, "entrega", "cartao", "", [("baguete-tradicional", 2), ("croissant-de-manteiga", 4)]),
    ("carla", -60, "retirada", "pix", "", [("pao-frances", 6), ("cafe-expresso", 2)]),
    ("rafael", 0, "retirada", "dinheiro", "", [("coxinha-de-frango", 4), ("suco-de-laranja-natural", 2)]),
    ("ana", 30, "entrega", "pix", "Interfone com defeito, ligar ao chegar.",
     [("pao-de-forma-integral", 1), ("bolo-de-cenoura-com-chocolate", 2), ("cappuccino", 2)]),
    ("joao", 60, "retirada", "cartao", "Pães bem assadinhos, por favor.",
     [("pao-frances", 12), ("sonho-de-creme", 3)]),
    ("carla", 90, "retirada", "pix", "", [("pao-de-queijo", 10), ("cafe-expresso", 3)]),
    ("rafael", 120, "entrega", "cartao", "", [("torta-de-limao", 4), ("pao-frances", 8)]),
]


class Command(BaseCommand):
    help = "Cadastra categorias, produtos, clientes, avaliações e pedidos de demonstração."

    @transaction.atomic
    def handle(self, *args, **opcoes):
        self.criar_categorias_e_produtos()
        clientes = self.criar_usuarios()
        self.criar_avaliacoes(clientes)
        self.criar_pedidos(clientes)
        self.stdout.write(self.style.SUCCESS("Padaria pronta! Rode: python manage.py runserver"))

    def criar_categorias_e_produtos(self):
        categorias = {}
        for nome, slug, ordem in CATEGORIAS:
            categorias[slug], _ = Categoria.objects.update_or_create(
                slug=slug, defaults={"nome": nome, "ordem": ordem})

        for cat, nome, slug, preco, unidade, destaque, descricao, ingredientes in PRODUTOS:
            produto, criado = Produto.objects.update_or_create(slug=slug, defaults={
                "categoria": categorias[cat], "nome": nome, "preco": Decimal(preco),
                "unidade": unidade, "destaque": destaque, "descricao": descricao,
                "ingredientes": ingredientes, "disponivel": True,
            })
            foto = PASTA_IMAGENS / f"{slug}.png"
            precisa_foto = not produto.imagem or not produto.imagem.storage.exists(produto.imagem.name)
            if foto.exists() and precisa_foto:
                with foto.open("rb") as arquivo:
                    produto.imagem.save(foto.name, File(arquivo), save=True)
        self.stdout.write(f"  {Categoria.objects.count()} categorias e {Produto.objects.count()} produtos")

    def criar_usuarios(self):
        maria, criada = User.objects.get_or_create(username="maria", defaults={
            "first_name": "Maria", "last_name": "Fernandes", "email": "maria@paoelar.com.br",
            "is_staff": True, "is_superuser": True})
        if criada:
            maria.set_password("padaria2026")
            maria.save()
        Perfil.objects.get_or_create(usuario=maria, defaults={"telefone": "(61) 99999-0000"})

        clientes = {}
        for usuario, nome, email, telefone, endereco in CLIENTES:
            cliente, criado = User.objects.get_or_create(
                username=usuario, defaults={"first_name": nome, "email": email})
            if criado:
                cliente.set_password("cliente2026")
                cliente.save()
            Perfil.objects.update_or_create(usuario=cliente, defaults={
                "telefone": telefone, "endereco": endereco})
            clientes[usuario] = cliente
        self.stdout.write("  usuários: maria (diretora) e clientes ana, joao, carla, rafael")
        return clientes

    def criar_avaliacoes(self, clientes):
        for dias, (slug, usuario, nota, comentario) in enumerate(AVALIACOES, start=1):
            avaliacao, criada = Avaliacao.objects.get_or_create(
                produto=Produto.objects.get(slug=slug), usuario=clientes[usuario],
                defaults={"nota": nota, "comentario": comentario})
            if criada:
                Avaliacao.objects.filter(pk=avaliacao.pk).update(
                    data=timezone.now() - timedelta(days=dias, hours=3 * dias))
        self.stdout.write(f"  {Avaliacao.objects.count()} avaliações")

    def criar_pedidos(self, clientes):
        if Pedido.objects.exists():
            self.stdout.write("  pedidos já existentes — nenhum pedido novo criado")
            return
        regras = settings.PADARIA
        intervalo = regras["INTERVALO_MINUTOS"]
        agora = timezone.localtime()
        minutos = (agora.minute // intervalo + 1) * intervalo
        base = agora.replace(minute=0, second=0, microsecond=0) + timedelta(minutes=minutos)
        fuso = timezone.get_current_timezone()
        limite = datetime.combine(agora.date(), regras["ULTIMO_HORARIO"], tzinfo=fuso)
        primeiro = datetime.combine(agora.date(), regras["PRIMEIRO_HORARIO"], tzinfo=fuso)
        base = min(max(base, primeiro + timedelta(hours=4)), limite - timedelta(minutes=120))

        for usuario, deslocamento, tipo, pagamento, obs, itens in PEDIDOS:
            cliente = clientes[usuario]
            horario = base + timedelta(minutes=deslocamento)
            if deslocamento <= -120:
                status = Pedido.Status.CONCLUIDO
            elif deslocamento < 0:
                status = Pedido.Status.PRONTO
            elif deslocamento <= 30:
                status = Pedido.Status.EM_PREPARO
            else:
                status = Pedido.Status.RECEBIDO
            pedido = Pedido.objects.create(
                cliente=cliente, tipo_entrega=tipo, agendado_para=horario,
                telefone=cliente.perfil.telefone,
                endereco=cliente.perfil.endereco if tipo == "entrega" else "",
                forma_pagamento=pagamento, observacoes=obs, status=status)
            for slug, quantidade in itens:
                produto = Produto.objects.get(slug=slug)
                ItemPedido.objects.create(pedido=pedido, produto=produto, nome_produto=produto.nome,
                                          preco_unitario=produto.preco, quantidade=quantidade)
            pedido.subtotal = sum(item.subtotal for item in pedido.itens.all())
            pedido.taxa_entrega = Pedido.calcular_taxa_entrega(pedido.subtotal, tipo)
            pedido.total = pedido.subtotal + pedido.taxa_entrega
            pedido.save()
            feito_em = min(horario - timedelta(minutes=95), timezone.now())
            Pedido.objects.filter(pk=pedido.pk).update(criado_em=feito_em)
        self.criar_pico_de_amanha(clientes)
        self.stdout.write(f"  {Pedido.objects.count()} pedidos de demonstração (hoje e amanhã cedo)")

    def criar_pico_de_amanha(self, clientes):
        fuso = timezone.get_current_timezone()
        amanha = timezone.localdate() + timedelta(days=1)
        capacidade = settings.PADARIA["PEDIDOS_POR_HORARIO"]
        lista = list(clientes.values())
        pao = Produto.objects.get(slug="pao-frances")
        for hora, minuto, quantidade_pedidos in [(7, 30, capacidade), (8, 0, capacidade - 2)]:
            horario = datetime(amanha.year, amanha.month, amanha.day, hora, minuto, tzinfo=fuso)
            for n in range(quantidade_pedidos):
                cliente = lista[n % len(lista)]
                qtd = 6 + 2 * (n % 4)
                pedido = Pedido.objects.create(
                    cliente=cliente, tipo_entrega="retirada", agendado_para=horario,
                    telefone=cliente.perfil.telefone, forma_pagamento="pix",
                    subtotal=pao.preco * qtd, total=pao.preco * qtd)
                ItemPedido.objects.create(pedido=pedido, produto=pao, nome_produto=pao.nome,
                                          preco_unitario=pao.preco, quantidade=qtd)
