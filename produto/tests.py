from io import BytesIO

from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.core.files.base import ContentFile
from django.test import TestCase
from django.urls import reverse
from PIL import Image

from loja.fabrica import criar_variacao

from . import estoque
from .dinheiro import em_reais
from .imagem import reduzir
from .models import Produto, Variacao


class VitrineTest(TestCase):
    def buscar(self, **filtros):
        return list(self.client.get(reverse('produto:lista'), filtros).context['produtos'])

    def test_busca_ignora_acentos_e_mantem_tudo_sem_termo(self):
        caneca = criar_variacao().produto
        relogio = Produto.objects.create(nome='Relógio', slug='relogio')
        Variacao.objects.create(produto=relogio, nome='30 cm', preco=10)

        self.assertEqual(self.buscar(termo='relogio'), [relogio])
        self.assertEqual(self.buscar(termo='RELÓGIO'), [relogio])
        self.assertEqual(self.buscar(termo='!!!'), [])
        self.assertEqual(self.buscar(), [relogio, caneca])

    def test_esconde_produto_desativado_ou_sem_variacao(self):
        desativado = criar_variacao().produto
        desativado.ativo = False
        desativado.save()
        Produto.objects.create(nome='Vazio', slug='vazio')

        self.assertEqual(self.buscar(), [])
        self.assertEqual(self.client.get(desativado.get_absolute_url()).status_code, 404)

    def test_oferta_e_a_variacao_mais_barata_contando_a_promocao(self):
        produto = criar_variacao(preco='50.00').produto
        promocao = Variacao.objects.create(
            produto=produto, nome='Grande', preco='80.00', preco_promocional='45.00'
        )

        self.assertEqual(Produto.objects.get().oferta, promocao)

    def test_recusa_promocao_maior_que_o_preco(self):
        variacao = criar_variacao(preco='50.00')
        variacao.preco_promocional = 60

        with self.assertRaises(ValidationError):
            variacao.full_clean()


class EstoqueNaAdministracaoTest(TestCase):
    def setUp(self):
        self.client.force_login(User.objects.create_superuser('admin'))
        self.variacao = criar_variacao(estoque=5, preco='50.00')

    def salvar(self, **campos):
        rota = reverse('admin:produto_variacao_change', args=[self.variacao.pk])
        dados = {'nome': 'Única', 'preco': '50.00', 'preco_promocional': '', 'ajuste': '', **campos}
        self.client.post(rota, dados)
        self.variacao.refresh_from_db()
        return self.variacao

    def test_venda_durante_a_edicao_nao_e_desfeita(self):
        estoque.retirar(self.variacao, 2)

        variacao = self.salvar(preco='60.00', estoque='5')

        self.assertEqual((variacao.preco, variacao.estoque), (60, 3))

    def test_ajuste_soma_e_nunca_deixa_negativo(self):
        self.assertEqual(self.salvar(ajuste='10').estoque, 15)
        self.assertEqual(self.salvar(ajuste='-15').estoque, 0)
        self.assertEqual(self.salvar(ajuste='-1').estoque, 0)

    def test_cadastra_produto_com_estoque_inicial(self):
        self.client.post(
            reverse('admin:produto_produto_add'),
            {
                'nome': 'Vaso',
                'slug': 'vaso',
                'descricao_curta': 'Vaso',
                'descricao_longa': 'Vaso',
                'ativo': 'on',
                'variacoes-TOTAL_FORMS': 1,
                'variacoes-INITIAL_FORMS': 0,
                'variacoes-0-nome': 'Médio',
                'variacoes-0-preco': '38.90',
                'variacoes-0-ajuste': 7,
            },
        )

        self.assertEqual(Variacao.objects.get(produto__slug='vaso').estoque, 7)


class ApresentacaoTest(TestCase):
    def test_valor_no_formato_brasileiro(self):
        self.assertEqual(em_reais(1234567.5), 'R$ 1.234.567,50')

    def test_imagem_grande_e_reduzida_sem_distorcer(self):
        original = BytesIO()
        Image.new('RGB', (2000, 1000)).save(original, 'JPEG')

        reduzida = reduzir(ContentFile(original.getvalue(), name='foto.jpg'))

        self.assertEqual(reduzida.name, 'foto.webp')
        self.assertEqual(Image.open(reduzida).size, (800, 400))
