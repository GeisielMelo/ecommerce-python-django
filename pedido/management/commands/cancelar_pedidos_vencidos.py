from django.core.management.base import BaseCommand

from pedido import servicos


class Command(BaseCommand):
    help = 'Cancela os pedidos que passaram do prazo de pagamento e devolve o estoque.'

    def handle(self, *args, **options):
        self.stdout.write(f'Pedidos cancelados: {servicos.cancelar_vencidos()}')
