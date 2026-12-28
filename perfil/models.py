from django.conf import settings
from django.core.validators import RegexValidator
from django.db import models

from .cpf import validar_cpf


class Estado(models.TextChoices):
    AC = 'AC', 'Acre'
    AL = 'AL', 'Alagoas'
    AP = 'AP', 'Amapá'
    AM = 'AM', 'Amazonas'
    BA = 'BA', 'Bahia'
    CE = 'CE', 'Ceará'
    DF = 'DF', 'Distrito Federal'
    ES = 'ES', 'Espírito Santo'
    GO = 'GO', 'Goiás'
    MA = 'MA', 'Maranhão'
    MT = 'MT', 'Mato Grosso'
    MS = 'MS', 'Mato Grosso do Sul'
    MG = 'MG', 'Minas Gerais'
    PA = 'PA', 'Pará'
    PB = 'PB', 'Paraíba'
    PR = 'PR', 'Paraná'
    PE = 'PE', 'Pernambuco'
    PI = 'PI', 'Piauí'
    RJ = 'RJ', 'Rio de Janeiro'
    RN = 'RN', 'Rio Grande do Norte'
    RS = 'RS', 'Rio Grande do Sul'
    RO = 'RO', 'Rondônia'
    RR = 'RR', 'Roraima'
    SC = 'SC', 'Santa Catarina'
    SP = 'SP', 'São Paulo'
    SE = 'SE', 'Sergipe'
    TO = 'TO', 'Tocantins'


class Perfil(models.Model):
    usuario = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, verbose_name='usuário'
    )
    cpf = models.CharField(
        'CPF',
        max_length=11,
        unique=True,
        validators=[validar_cpf],
        error_messages={'unique': 'Este CPF já tem cadastro.'},
    )
    cep = models.CharField(
        'CEP', max_length=8, validators=[RegexValidator(r'^\d{8}$', 'Digite os 8 números do CEP.')]
    )
    endereco = models.CharField('endereço', max_length=100)
    numero = models.CharField('número', max_length=10)
    complemento = models.CharField(max_length=50, blank=True)
    bairro = models.CharField(max_length=60)
    cidade = models.CharField(max_length=60)
    estado = models.CharField(max_length=2, choices=Estado)

    class Meta:
        verbose_name_plural = 'perfis'

    def __str__(self):
        return str(self.usuario)

    @property
    def endereco_completo(self):
        rua = ', '.join(filter(None, [self.endereco, self.numero, self.complemento]))
        cep = f'{self.cep[:5]}-{self.cep[5:]}'
        return f'{rua}\n{self.bairro}, {self.cidade} - {self.estado}\nCEP {cep}'
