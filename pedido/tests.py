from concurrent.futures import ThreadPoolExecutor
from decimal import Decimal
from unittest.mock import Mock

from django.contrib.auth.models import User
from django.core.management import call_command
from django.db import connection
from django.test import TestCase, TransactionTestCase
from django.urls import reverse
from django.utils import timezone

from carrinho.carrinho import ItemDoCarrinho
from loja.fabrica import OUTRO_CPF, criar_cliente, criar_variacao
from produto.estoque import EstoqueInsuficiente

from . import servicos
from .models import PRAZO_PARA_PAGAR, Pedido, TransicaoInvalida
from .pagamento import CartaoDeTeste, PagamentoRecusado, PagamentoSimulado


def pedir(usuario, *itens):
    return servicos.criar(usuario, [ItemDoCarrinho(*item) for item in itens])


def vencer(pedido):
    Pedido.objects.filter(pk=pedido.pk).update(criado_em=timezone.now() - PRAZO_PARA_PAGAR)


class ServicosTest(TestCase):
    def setUp(self):
        self.cliente = criar_cliente()
        self.variacao = criar_variacao(estoque=5, preco='50.00')
        self.pagamento = Mock(wraps=PagamentoSimulado())

    def conferir(self, pedido, status, estoque):
        pedido.refresh_from_db()
        self.variacao.refresh_from_db()
        self.assertEqual((pedido.status, self.variacao.estoque), (status, estoque))

    def pagar(self, pedido, cartao=CartaoDeTeste.APROVADO):
        servicos.pagar(pedido.pk, cartao, self.pagamento)

    def test_pedido_reserva_o_estoque_e_guarda_preco_e_endereco(self):
        pedido = pedir(self.cliente, (self.variacao, 2))
        self.conferir(pedido, Pedido.Status.AGUARDANDO, estoque=3)

        self.variacao.preco = 999
        self.variacao.save()
        self.cliente.perfil.cidade = 'Recife'
        self.cliente.perfil.save()

        pedido = Pedido.objects.get()
        self.assertEqual(pedido.total, Decimal('100.00'))
        self.assertIn('São Paulo', pedido.entrega)

    def test_sem_estoque_de_um_item_nada_e_reservado(self):
        esgotada = criar_variacao('Vaso', estoque=0)

        with self.assertRaises(EstoqueInsuficiente):
            pedir(self.cliente, (self.variacao, 2), (esgotada, 1))

        self.variacao.refresh_from_db()
        self.assertEqual(self.variacao.estoque, 5)
        self.assertFalse(Pedido.objects.exists())

    def test_cartao_recusado_deixa_tentar_de_novo(self):
        pedido = pedir(self.cliente, (self.variacao, 1))

        with self.assertRaises(PagamentoRecusado):
            self.pagar(pedido, CartaoDeTeste.RECUSADO)
        self.conferir(pedido, Pedido.Status.AGUARDANDO, estoque=4)

        self.pagar(pedido)
        self.conferir(pedido, Pedido.Status.PAGO, estoque=4)

    def test_pagar_duas_vezes_cobra_uma(self):
        pedido = pedir(self.cliente, (self.variacao, 2))

        self.pagar(pedido)
        self.pagar(pedido)

        self.pagamento.cobrar.assert_called_once_with(Decimal('100.00'), CartaoDeTeste.APROVADO)

    def test_cancelar_pago_devolve_estoque_e_dinheiro_uma_vez(self):
        pedido = pedir(self.cliente, (self.variacao, 2))
        self.pagar(pedido)
        pedido.refresh_from_db()

        servicos.cancelar(pedido.pk, self.pagamento)
        with self.assertRaises(TransicaoInvalida):
            servicos.cancelar(pedido.pk, self.pagamento)

        self.conferir(pedido, Pedido.Status.CANCELADO, estoque=5)
        self.pagamento.estornar.assert_called_once_with(pedido.codigo_pagamento)

    def test_enviado_nao_pode_ser_cancelado(self):
        pedido = pedir(self.cliente, (self.variacao, 2))
        self.pagar(pedido)
        servicos.enviar(pedido.pk)

        with self.assertRaises(TransicaoInvalida):
            servicos.cancelar(pedido.pk, self.pagamento)
        self.conferir(pedido, Pedido.Status.ENVIADO, estoque=3)

    def test_nao_envia_sem_pagamento(self):
        pedido = pedir(self.cliente, (self.variacao, 1))

        with self.assertRaises(TransicaoInvalida):
            servicos.enviar(pedido.pk)

    def test_prazo_vencido_impede_o_pagamento(self):
        pedido = pedir(self.cliente, (self.variacao, 1))
        vencer(pedido)

        with self.assertRaises(servicos.PrazoEncerrado):
            self.pagar(pedido)
        self.pagamento.cobrar.assert_not_called()

    def test_comando_cancela_so_o_que_venceu_sem_pagamento(self):
        vencido, pago, recente = (pedir(self.cliente, (self.variacao, 1)) for _ in range(3))
        self.pagar(pago)
        vencer(vencido)
        vencer(pago)

        call_command('cancelar_pedidos_vencidos', stdout=Mock())

        self.conferir(vencido, Pedido.Status.CANCELADO, estoque=3)
        self.conferir(pago, Pedido.Status.PAGO, estoque=3)
        self.conferir(recente, Pedido.Status.AGUARDANDO, estoque=3)


class DisputaTest(TransactionTestCase):
    def ao_mesmo_tempo(self, acao, vezes=6):
        def executar(_):
            try:
                return acao()
            except (EstoqueInsuficiente, TransicaoInvalida) as erro:
                return erro
            finally:
                connection.close()

        with ThreadPoolExecutor(vezes) as executor:
            return list(executor.map(executar, range(vezes)))

    def test_a_ultima_unidade_vai_para_um_cliente_so(self):
        cliente, variacao = criar_cliente(), criar_variacao(estoque=1)

        resultados = self.ao_mesmo_tempo(lambda: pedir(cliente, (variacao, 1)))

        variacao.refresh_from_db()
        self.assertEqual(sum(isinstance(r, Pedido) for r in resultados), 1)
        self.assertEqual((variacao.estoque, Pedido.objects.count()), (0, 1))

    def test_cliques_repetidos_em_pagar_cobram_uma_vez(self):
        pedido = pedir(criar_cliente(), (criar_variacao(), 1))
        pagamento = Mock(wraps=PagamentoSimulado())

        self.ao_mesmo_tempo(lambda: servicos.pagar(pedido.pk, CartaoDeTeste.APROVADO, pagamento))

        self.assertEqual(pagamento.cobrar.call_count, 1)


class CompraTest(TestCase):
    def setUp(self):
        self.variacao = criar_variacao(estoque=5)

    def encher_carrinho(self):
        dados = {'variacao': self.variacao.pk, 'quantidade': 2}
        self.client.post(reverse('carrinho:adicionar'), dados)

    def test_compra_do_carrinho_ate_a_entrega(self):
        self.client.force_login(criar_cliente())
        self.encher_carrinho()

        resposta = self.client.post(reverse('pedido:novo'), follow=True)
        pedido = Pedido.objects.get()
        self.assertRedirects(resposta, pedido.get_absolute_url())
        self.assertEqual(resposta.context['quantidade_no_carrinho'], 0)

        self.client.post(reverse('pedido:pagar', args=[pedido.pk]), {'cartao': 'aprovado'})
        servicos.enviar(pedido.pk)
        self.client.post(reverse('pedido:confirmar_entrega', args=[pedido.pk]))

        pedido.refresh_from_db()
        self.assertEqual(pedido.status, Pedido.Status.ENTREGUE)

    def test_abrir_a_pagina_de_compra_nao_cria_pedido(self):
        self.client.force_login(criar_cliente())
        self.encher_carrinho()

        self.assertContains(self.client.get(reverse('pedido:novo')), 'Fazer pedido')
        self.assertFalse(Pedido.objects.exists())

    def test_sem_endereco_vai_para_os_dados(self):
        self.client.force_login(User.objects.create_user('novo'))
        self.encher_carrinho()

        resposta = self.client.post(reverse('pedido:novo'))

        self.assertRedirects(resposta, reverse('perfil:dados'))
        self.assertFalse(Pedido.objects.exists())

    def test_pedido_de_outra_pessoa_nao_existe_para_mim(self):
        pedido = pedir(criar_cliente(), (self.variacao, 1))
        self.client.force_login(criar_cliente('bia', OUTRO_CPF))

        self.assertEqual(self.client.get(pedido.get_absolute_url()).status_code, 404)
        for rota in ('pagar', 'cancelar', 'confirmar_entrega'):
            resposta = self.client.post(
                reverse(f'pedido:{rota}', args=[pedido.pk]), {'cartao': 'aprovado'}
            )
            self.assertEqual(resposta.status_code, 404)
        pedido.refresh_from_db()
        self.assertEqual(pedido.status, Pedido.Status.AGUARDANDO)


class AdministracaoTest(TestCase):
    def test_acoes_mudam_o_pedido_pelas_regras(self):
        self.client.force_login(User.objects.create_superuser('admin'))
        variacao = criar_variacao(estoque=5)
        cliente = criar_cliente()
        pago, aguardando = (pedir(cliente, (variacao, 1)) for _ in range(2))
        servicos.pagar(pago.pk, CartaoDeTeste.APROVADO)

        resposta = self.client.post(
            reverse('admin:pedido_pedido_changelist'),
            {'action': 'marcar_como_enviado', '_selected_action': [pago.pk, aguardando.pk]},
            follow=True,
        )

        pago.refresh_from_db()
        aguardando.refresh_from_db()
        self.assertEqual(pago.status, Pedido.Status.ENVIADO)
        self.assertEqual(aguardando.status, Pedido.Status.AGUARDANDO)
        self.assertContains(resposta, 'não pode mudar para')
