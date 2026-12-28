from django.contrib import messages
from django.shortcuts import redirect, render
from django.views.decorators.http import require_GET, require_POST

from .carrinho import Carrinho, somar
from .forms import EscolhaForm


@require_GET
def ver(request):
    carrinho = Carrinho(request.session)
    for variacao in carrinho.ajustar_ao_estoque():
        messages.warning(request, f'Restam {variacao.estoque} de {variacao}. Ajustamos o carrinho.')
    itens = carrinho.itens()
    return render(request, 'carrinho/ver.html', {'itens': itens, 'total': somar(itens)})


@require_POST
def adicionar(request):
    return _mudar(request, Carrinho.adicionar)


@require_POST
def alterar(request):
    return _mudar(request, Carrinho.alterar)


def _mudar(request, mudanca):
    form = EscolhaForm(request.POST)
    if not form.is_valid():
        messages.error(request, 'Escolha um produto e uma quantidade válida.')
        return redirect('carrinho:ver')

    variacao, quantidade = form.cleaned_data['variacao'], form.cleaned_data['quantidade']
    coube_no_estoque = mudanca(Carrinho(request.session), variacao, quantidade)
    if not coube_no_estoque:
        messages.warning(request, f'Só temos {variacao.estoque} de {variacao} em estoque.')
    return redirect('carrinho:ver')
