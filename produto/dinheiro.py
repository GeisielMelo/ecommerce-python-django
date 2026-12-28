def em_reais(valor):
    return f'R$ {valor:,.2f}'.translate(str.maketrans(',.', '.,'))
