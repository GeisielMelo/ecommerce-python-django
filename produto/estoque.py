from django.db.models import F

from .models import Variacao


class EstoqueInsuficiente(Exception):
    def __init__(self, variacao):
        super().__init__(f'Não há estoque suficiente de {variacao}.')


def retirar(variacao, quantidade):
    com_estoque = Variacao.objects.filter(pk=variacao.pk, estoque__gte=quantidade)
    if not com_estoque.update(estoque=F('estoque') - quantidade):
        raise EstoqueInsuficiente(variacao)


def devolver(variacao_id, quantidade):
    Variacao.objects.filter(pk=variacao_id).update(estoque=F('estoque') + quantidade)
