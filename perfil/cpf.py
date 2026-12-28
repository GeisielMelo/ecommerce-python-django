from django.core.exceptions import ValidationError


def validar_cpf(cpf):
    repetido = len(set(cpf)) == 1
    if len(cpf) != 11 or not cpf.isdigit() or repetido or cpf[9:] != _verificadores(cpf[:9]):
        raise ValidationError('Digite um CPF válido.')


def _verificadores(base):
    primeiro = _digito(base)
    return primeiro + _digito(base + primeiro)


def _digito(numeros):
    pesos = range(len(numeros) + 1, 1, -1)
    soma = sum(int(numero) * peso for numero, peso in zip(numeros, pesos, strict=True))
    return str(soma * 10 % 11 % 10)
