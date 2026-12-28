import json
from pathlib import Path

from django.conf import settings
from django.contrib.auth.models import User
from django.core.files import File
from django.core.management import call_command
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from perfil.models import Perfil
from produto.models import Produto, Variacao

PASTA = Path(__file__).resolve().parents[2]


class Command(BaseCommand):
    help = 'Cria o banco com produtos de exemplo, uma conta de cliente e uma de administração.'

    def handle(self, *args, **options):
        if not settings.DEBUG:
            raise CommandError('A demonstração usa senhas conhecidas e só funciona com DEBUG=true.')
        call_command('migrate', verbosity=0)
        with transaction.atomic():
            _criar_contas()
            _criar_produtos()
        self.stdout.write(self.style.SUCCESS('Pronto. Inicie com: python manage.py runserver'))


def _criar_contas():
    if not User.objects.filter(username='admin').exists():
        User.objects.create_superuser('admin', 'admin@example.com', 'admin', first_name='Admin')
    if not User.objects.filter(username='cliente').exists():
        cliente = User.objects.create_user(
            'cliente', 'cliente@example.com', 'cliente', first_name='Ana', last_name='Souza'
        )
        Perfil.objects.create(
            usuario=cliente,
            cpf='52998224725',
            cep='01001000',
            endereco='Praça da Sé',
            numero='100',
            bairro='Sé',
            cidade='São Paulo',
            estado='SP',
        )


def _criar_produtos():
    dados = json.loads((PASTA / 'produtos.json').read_text(encoding='utf-8'))
    for campos in dados:
        variacoes = campos.pop('variacoes')
        produto, criado = Produto.objects.get_or_create(slug=campos['slug'], defaults=campos)
        if not criado:
            continue
        with (PASTA / 'imagens' / f'{produto.slug}.webp').open('rb') as imagem:
            produto.imagem.save(f'{produto.slug}.webp', File(imagem))
        Variacao.objects.bulk_create(
            Variacao(
                produto=produto,
                nome=nome,
                preco=preco,
                preco_promocional=preco_promocional,
                estoque=estoque,
            )
            for nome, preco, preco_promocional, estoque in variacoes
        )
