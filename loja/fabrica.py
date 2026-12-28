from django.contrib.auth.models import User

from perfil.models import Perfil
from produto.models import Produto, Variacao

CPF = '52998224725'
OUTRO_CPF = '11144477735'

ENDERECO = {
    'cep': '01001000',
    'endereco': 'Praça da Sé',
    'numero': '100',
    'bairro': 'Sé',
    'cidade': 'São Paulo',
    'estado': 'SP',
}


def criar_cliente(username='ana', cpf=CPF):
    usuario = User.objects.create_user(username, f'{username}@example.com', 'senha-de-teste')
    Perfil.objects.create(usuario=usuario, cpf=cpf, **ENDERECO)
    return usuario


def criar_variacao(nome='Caneca', estoque=5, preco='50.00', **campos):
    produto = Produto.objects.create(nome=nome, slug=nome.lower(), descricao_curta=nome)
    return Variacao.objects.create(
        produto=produto, nome='Única', preco=preco, estoque=estoque, **campos
    )
