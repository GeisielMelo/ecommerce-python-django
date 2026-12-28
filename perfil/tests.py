from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.test import SimpleTestCase, TestCase
from django.urls import reverse

from loja.fabrica import CPF, ENDERECO, OUTRO_CPF, criar_cliente, criar_variacao

from .cpf import validar_cpf


class CpfTest(SimpleTestCase):
    def test_aceita_cpf_com_digitos_certos(self):
        for cpf in (CPF, OUTRO_CPF, '12345678909'):
            validar_cpf(cpf)

    def test_recusa_cpf_errado(self):
        for cpf in ('52998224724', '52998224735', '11111111111', '5299822472', '5299822472a', ''):
            with self.subTest(cpf=cpf), self.assertRaises(ValidationError):
                validar_cpf(cpf)


class ContaTest(TestCase):
    def cadastrar(self, **campos):
        dados = {
            'first_name': 'Bia',
            'last_name': 'Lima',
            'email': 'bia@example.com',
            'username': 'bia',
            'password1': 'senha-de-teste',
            'password2': 'senha-de-teste',
            'cpf': '111.444.777-35',
            **ENDERECO,
            'cep': '01001-000',
            **campos,
        }
        return self.client.post(reverse('perfil:cadastrar'), dados)

    def test_cadastro_entra_e_mantem_o_carrinho(self):
        dados = {'variacao': criar_variacao().pk, 'quantidade': 2}
        self.client.post(reverse('carrinho:adicionar'), dados)

        self.assertRedirects(self.cadastrar(), reverse('carrinho:ver'))

        resposta = self.client.get(reverse('carrinho:ver'))
        self.assertEqual(resposta.context['quantidade_no_carrinho'], 2)
        self.assertEqual(resposta.context['user'].perfil.cpf, OUTRO_CPF)
        self.assertEqual(resposta.context['user'].perfil.cep, '01001000')

    def test_dado_repetido_ou_invalido_nao_cria_conta(self):
        User.objects.filter(pk=criar_cliente().pk).update(email='Ana@Example.com')
        for campos in (
            {'email': 'ana@example.com'},
            {'cpf': CPF},
            {'username': 'ana'},
            {'cep': '123'},
        ):
            with self.subTest(campos):
                self.assertEqual(self.cadastrar(**campos).status_code, 200)
                self.assertEqual(User.objects.count(), 1)

    def test_editar_mantem_o_proprio_email_e_recusa_o_de_outra_pessoa(self):
        criar_cliente()
        bia = criar_cliente('bia', OUTRO_CPF)
        self.client.force_login(bia)
        dados = {'first_name': 'Bia', 'last_name': 'Lima', 'cpf': OUTRO_CPF, **ENDERECO}

        self.client.post(
            reverse('perfil:dados'), {**dados, 'email': 'ana@example.com', 'cidade': 'Natal'}
        )
        bia.refresh_from_db()
        self.assertEqual((bia.email, bia.perfil.cidade), ('bia@example.com', 'São Paulo'))

        self.client.post(
            reverse('perfil:dados'), {**dados, 'email': 'bia@example.com', 'cidade': 'Olinda'}
        )
        bia = User.objects.get(username='bia')
        self.assertEqual((bia.first_name, bia.perfil.cidade), ('Bia', 'Olinda'))

    def test_entrar_nao_manda_para_outro_site(self):
        criar_cliente()

        resposta = self.client.post(
            reverse('perfil:entrar'),
            {'username': 'ana', 'password': 'senha-de-teste', 'next': 'https://example.org/'},
        )

        self.assertRedirects(resposta, reverse('produto:lista'))
