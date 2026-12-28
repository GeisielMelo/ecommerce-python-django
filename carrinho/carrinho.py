from dataclasses import dataclass

from produto.models import Variacao

CHAVE = 'carrinho'


@dataclass(frozen=True)
class ItemDoCarrinho:
    variacao: Variacao
    quantidade: int

    @property
    def subtotal(self):
        return self.variacao.preco_atual * self.quantidade


class Carrinho:
    def __init__(self, sessao):
        self._sessao = sessao
        self._quantidades = dict(sessao.get(CHAVE, {}))

    @property
    def quantidade_total(self):
        return sum(self._quantidades.values())

    def itens(self):
        variacoes = Variacao.objects.filter(pk__in=self._quantidades, produto__ativo=True)
        return [
            ItemDoCarrinho(variacao, self._quantidades[str(variacao.pk)])
            for variacao in variacoes.select_related('produto')
        ]

    def adicionar(self, variacao, quantidade):
        ja_escolhida = self._quantidades.get(str(variacao.pk), 0)
        return self.alterar(variacao, ja_escolhida + quantidade)

    def alterar(self, variacao, quantidade):
        aceita = min(quantidade, variacao.estoque)
        if aceita > 0:
            self._quantidades[str(variacao.pk)] = aceita
        else:
            self._quantidades.pop(str(variacao.pk), None)
        self._salvar()
        return aceita == quantidade

    def ajustar_ao_estoque(self):
        itens = self.itens()
        ajustados = [item for item in itens if item.quantidade > item.variacao.estoque]
        for item in ajustados:
            self.alterar(item.variacao, item.quantidade)
        self._descartar_fora_de_venda(itens)
        return [item.variacao for item in ajustados]

    def esvaziar(self):
        self._quantidades = {}
        self._salvar()

    def _descartar_fora_de_venda(self, itens):
        a_venda = {str(item.variacao.pk) for item in itens}
        if self._quantidades.keys() - a_venda:
            self._quantidades = {
                chave: valor for chave, valor in self._quantidades.items() if chave in a_venda
            }
            self._salvar()

    def _salvar(self):
        self._sessao[CHAVE] = self._quantidades


def somar(itens):
    return sum(item.subtotal for item in itens)
