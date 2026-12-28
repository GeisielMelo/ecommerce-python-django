from django.conf import settings
from django.db import models

from pedido.models import ItemPedido, Pedido
from produto.models import Produto


class Avaliacao(models.Model):
    class Nota(models.IntegerChoices):
        OTIMO = 5, '5, ótimo'
        BOM = 4, '4, bom'
        REGULAR = 3, '3, regular'
        RUIM = 2, '2, ruim'
        PESSIMO = 1, '1, péssimo'

    produto = models.ForeignKey(Produto, on_delete=models.CASCADE, related_name='avaliacoes')
    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, verbose_name='cliente'
    )
    nota = models.PositiveSmallIntegerField(choices=Nota)
    comentario = models.TextField('comentário', max_length=1000, blank=True)
    criada_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'avaliação'
        verbose_name_plural = 'avaliações'
        ordering = ['-id']
        constraints = [
            models.UniqueConstraint(fields=['produto', 'usuario'], name='uma_avaliacao_por_cliente')
        ]

    def __str__(self):
        return f'{self.produto}: {self.nota}'


def recebeu(usuario, produto):
    return ItemPedido.objects.filter(
        variacao__produto=produto,
        pedido__usuario=usuario,
        pedido__status=Pedido.Status.ENTREGUE,
    ).exists()
