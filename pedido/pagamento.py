from typing import Protocol
from uuid import uuid4

from django.db import models


class PagamentoRecusado(Exception):
    pass


class Pagamento(Protocol):
    def cobrar(self, valor, cartao) -> str: ...

    def estornar(self, codigo) -> None: ...


class CartaoDeTeste(models.TextChoices):
    APROVADO = 'aprovado', 'Cartão que aprova'
    RECUSADO = 'recusado', 'Cartão que recusa'


class PagamentoSimulado:
    def cobrar(self, valor, cartao):
        if cartao == CartaoDeTeste.RECUSADO:
            raise PagamentoRecusado('O cartão foi recusado. Tente com outro.')
        return f'simulado-{uuid4().hex}'

    def estornar(self, codigo):
        return None
