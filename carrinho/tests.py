from decimal import Decimal

from django.test import TestCase
from django.urls import reverse

from loja.fabrica import criar_variacao


class CarrinhoTest(TestCase):
    def setUp(self):
        self.variacao = criar_variacao(estoque=5, preco='50.00')

    def enviar(self, rota, quantidade):
        dados = {'variacao': self.variacao.pk, 'quantidade': quantidade}
        return self.client.post(reverse(f'carrinho:{rota}'), dados, follow=True)

    def quantidades(self, resposta):
        return [item.quantidade for item in resposta.context['itens']]

    def test_somar_o_mesmo_produto_para_no_estoque(self):
        self.enviar('adicionar', 3)
        resposta = self.enviar('adicionar', 4)

        self.assertEqual(self.quantidades(resposta), [5])
        self.assertContains(resposta, 'Só temos 5')

    def test_quantidade_zero_remove(self):
        self.enviar('adicionar', 3)

        self.assertEqual(self.quantidades(self.enviar('alterar', 0)), [])

    def test_recusa_quantidade_negativa(self):
        self.enviar('adicionar', 3)

        self.assertEqual(self.quantidades(self.enviar('adicionar', -2)), [3])

    def test_cobra_o_preco_atual_e_nao_o_de_quando_foi_adicionado(self):
        self.enviar('adicionar', 2)
        self.variacao.preco = Decimal('70.00')
        self.variacao.save()

        resposta = self.client.get(reverse('carrinho:ver'))

        self.assertEqual(resposta.context['total'], Decimal('140.00'))

    def test_acompanha_estoque_e_produto_que_saiu_de_venda(self):
        self.enviar('adicionar', 4)
        self.variacao.estoque = 1
        self.variacao.save()
        self.assertEqual(self.quantidades(self.client.get(reverse('carrinho:ver'))), [1])

        self.variacao.produto.ativo = False
        self.variacao.produto.save()
        resposta = self.client.get(reverse('carrinho:ver'))
        self.assertEqual(self.quantidades(resposta), [])
        self.assertEqual(resposta.context['quantidade_no_carrinho'], 0)

    def test_um_link_nao_muda_o_carrinho(self):
        resposta = self.client.get(
            reverse('carrinho:adicionar'), {'variacao': self.variacao.pk, 'quantidade': 1}
        )

        self.assertEqual(resposta.status_code, 405)
