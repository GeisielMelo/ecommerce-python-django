from django.db import transaction

from produto import estoque

from .models import ItemPedido, Pedido
from .pagamento import Pagamento, PagamentoSimulado


class PrazoEncerrado(Exception):
    pass


pagamento_padrao = PagamentoSimulado()


@transaction.atomic
def criar(usuario, itens):
    pedido = Pedido.objects.create(usuario=usuario, entrega=usuario.perfil.endereco_completo)
    for item in sorted(itens, key=lambda item: item.variacao.pk):
        estoque.retirar(item.variacao, item.quantidade)
    ItemPedido.objects.bulk_create(
        ItemPedido(
            pedido=pedido,
            variacao=item.variacao,
            descricao=str(item.variacao),
            preco=item.variacao.preco_atual,
            quantidade=item.quantidade,
        )
        for item in itens
    )
    return pedido


@transaction.atomic
def pagar(pedido_id, cartao, pagamento: Pagamento = pagamento_padrao):
    pedido = _travar(pedido_id)
    if pedido.status == Pedido.Status.PAGO:
        return
    pedido.mudar_para(Pedido.Status.PAGO)
    if pedido.passou_do_prazo:
        raise PrazoEncerrado('O prazo para pagar este pedido terminou.')
    pedido.codigo_pagamento = pagamento.cobrar(pedido.total, cartao)
    pedido.save()


@transaction.atomic
def cancelar(pedido_id, pagamento: Pagamento = pagamento_padrao):
    pedido = _travar(pedido_id)
    pedido.mudar_para(Pedido.Status.CANCELADO)
    pedido.save()
    for item in pedido.itens.all():
        estoque.devolver(item.variacao_id, item.quantidade)
    if pedido.codigo_pagamento:
        pagamento.estornar(pedido.codigo_pagamento)


def enviar(pedido_id):
    _mudar_status(pedido_id, Pedido.Status.ENVIADO)


def confirmar_entrega(pedido_id):
    _mudar_status(pedido_id, Pedido.Status.ENTREGUE)


@transaction.atomic
def cancelar_vencidos():
    vencidos = list(Pedido.objects.vencidos().select_for_update())
    for pedido in vencidos:
        cancelar(pedido.pk)
    return len(vencidos)


@transaction.atomic
def _mudar_status(pedido_id, status):
    pedido = _travar(pedido_id)
    pedido.mudar_para(status)
    pedido.save()


def _travar(pedido_id):
    return Pedido.objects.select_for_update().get(pk=pedido_id)
