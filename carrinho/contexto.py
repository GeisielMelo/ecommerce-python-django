from .carrinho import Carrinho


def quantidade_no_carrinho(request):
    return {'quantidade_no_carrinho': Carrinho(request.session).quantidade_total}
