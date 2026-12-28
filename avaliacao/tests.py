from django.test import TestCase
from django.urls import reverse

from carrinho.carrinho import ItemDoCarrinho
from loja.fabrica import OUTRO_CPF, criar_cliente, criar_variacao
from pedido import servicos
from pedido.pagamento import CartaoDeTeste

from .models import Avaliacao


class AvaliacaoTest(TestCase):
    def setUp(self):
        self.cliente = criar_cliente()
        self.variacao = criar_variacao()
        self.client.force_login(self.cliente)

    def avaliar(self, nota):
        rota = reverse('avaliacao:avaliar', args=[self.variacao.produto.slug])
        return self.client.post(rota, {'nota': nota, 'comentario': 'Boa'}, follow=True)

    def notas(self):
        return list(Avaliacao.objects.values_list('nota', flat=True))

    def test_so_avalia_depois_de_receber(self):
        pedido = servicos.criar(self.cliente, [ItemDoCarrinho(self.variacao, 1)])
        servicos.pagar(pedido.pk, CartaoDeTeste.APROVADO)
        servicos.enviar(pedido.pk)
        self.avaliar(5)
        self.assertEqual(self.notas(), [])

        servicos.confirmar_entrega(pedido.pk)
        self.assertContains(self.avaliar(5), 'Nota 5,0 em 1 avaliação')

        self.avaliar(2)
        self.assertEqual(self.notas(), [2])

        self.avaliar(9)
        self.assertEqual(self.notas(), [2])

        self.client.force_login(criar_cliente('bia', OUTRO_CPF))
        self.avaliar(1)
        self.assertEqual(self.notas(), [2])
