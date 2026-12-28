from datetime import timedelta

from django.conf import settings
from django.db import models
from django.urls import reverse
from django.utils import timezone

from produto.models import Variacao

PRAZO_PARA_PAGAR = timedelta(hours=1)


class TransicaoInvalida(Exception):
    pass


class PedidoQuerySet(models.QuerySet):
    def vencidos(self):
        limite = timezone.now() - PRAZO_PARA_PAGAR
        return self.filter(status=Pedido.Status.AGUARDANDO, criado_em__lte=limite)


class Pedido(models.Model):
    class Status(models.TextChoices):
        AGUARDANDO = 'aguardando', 'Aguardando pagamento'
        PAGO = 'pago', 'Pago'
        ENVIADO = 'enviado', 'Enviado'
        ENTREGUE = 'entregue', 'Entregue'
        CANCELADO = 'cancelado', 'Cancelado'

    TRANSICOES = {
        Status.AGUARDANDO: {Status.PAGO, Status.CANCELADO},
        Status.PAGO: {Status.ENVIADO, Status.CANCELADO},
        Status.ENVIADO: {Status.ENTREGUE},
        Status.ENTREGUE: set(),
        Status.CANCELADO: set(),
    }

    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='pedidos',
        verbose_name='cliente',
    )
    status = models.CharField(max_length=10, choices=Status, default=Status.AGUARDANDO)
    entrega = models.TextField('endereço de entrega')
    codigo_pagamento = models.CharField('código do pagamento', max_length=40, blank=True)
    criado_em = models.DateTimeField(auto_now_add=True)

    objects = PedidoQuerySet.as_manager()

    class Meta:
        ordering = ['-id']

    def __str__(self):
        return f'Pedido {self.pk}'

    def get_absolute_url(self):
        return reverse('pedido:detalhe', args=[self.pk])

    @property
    def total(self):
        return sum(item.subtotal for item in self.itens.all())

    @property
    def pagar_ate(self):
        return self.criado_em + PRAZO_PARA_PAGAR

    @property
    def passou_do_prazo(self):
        return timezone.now() >= self.pagar_ate

    @property
    def pode_ser_pago(self):
        return self._aceita(self.Status.PAGO) and not self.passou_do_prazo

    @property
    def pode_ser_cancelado(self):
        return self._aceita(self.Status.CANCELADO)

    @property
    def foi_enviado(self):
        return self.status == self.Status.ENVIADO

    @property
    def foi_entregue(self):
        return self.status == self.Status.ENTREGUE

    def mudar_para(self, status):
        if not self._aceita(status):
            raise TransicaoInvalida(
                f'{self} está como "{self.get_status_display()}" e não pode mudar para '
                f'"{status.label}".'
            )
        self.status = status

    def _aceita(self, status):
        return status in self.TRANSICOES[self.Status(self.status)]


class ItemPedido(models.Model):
    pedido = models.ForeignKey(Pedido, on_delete=models.CASCADE, related_name='itens')
    variacao = models.ForeignKey(
        Variacao, on_delete=models.SET_NULL, null=True, verbose_name='variação'
    )
    descricao = models.CharField('descrição', max_length=180)
    preco = models.DecimalField('preço', max_digits=10, decimal_places=2)
    quantidade = models.PositiveIntegerField()

    class Meta:
        verbose_name = 'item'
        verbose_name_plural = 'itens'

    def __str__(self):
        return f'{self.quantidade}x {self.descricao}'

    @property
    def subtotal(self):
        return self.preco * self.quantidade
