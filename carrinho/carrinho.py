from dataclasses import dataclass
from decimal import Decimal

from catalogo.models import Produto

CHAVE_NA_SESSAO = "carrinho"
QUANTIDADE_MAXIMA = 99


@dataclass
class ItemCarrinho:
    produto: Produto
    quantidade: int

    @property
    def subtotal(self):
        return self.produto.preco * self.quantidade


class Carrinho:
    def __init__(self, request):
        self.sessao = request.session
        self.quantidades = dict(self.sessao.get(CHAVE_NA_SESSAO, {}))
        self._itens = None

    def adicionar(self, produto, quantidade=1):
        chave = str(produto.id)
        nova = self.quantidades.get(chave, 0) + int(quantidade)
        self.definir(produto, nova)

    def definir(self, produto, quantidade):
        quantidade = min(int(quantidade), QUANTIDADE_MAXIMA)
        if quantidade <= 0:
            self.remover(produto)
            return
        self.quantidades[str(produto.id)] = quantidade
        self._salvar()

    def remover(self, produto):
        self.quantidades.pop(str(produto.id), None)
        self._salvar()

    def limpar(self):
        self.quantidades = {}
        self._salvar()

    def _salvar(self):
        self.sessao[CHAVE_NA_SESSAO] = self.quantidades
        self._itens = None

    def itens(self):
        if self._itens is None:
            produtos = (Produto.objects.filter(id__in=self.quantidades.keys())
                        .select_related("categoria"))
            self._itens = [ItemCarrinho(p, self.quantidades[str(p.id)]) for p in produtos]
        return self._itens

    def __iter__(self):
        return iter(self.itens())

    def __len__(self):
        return sum(self.quantidades.values())

    def quantidade_de(self, produto):
        return self.quantidades.get(str(produto.id), 0)

    @property
    def total(self):
        return sum((item.subtotal for item in self.itens()), Decimal("0.00"))

    def indisponiveis(self):
        return [item.produto for item in self.itens() if not item.produto.disponivel]
