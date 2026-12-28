from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.decorators import method_decorator
from django.views.decorators.http import require_POST
from django.views.generic import ListView

from carrinho.carrinho import Carrinho, somar
from produto.estoque import EstoqueInsuficiente

from . import servicos
from .forms import PagamentoForm
from .models import Pedido, TransicaoInvalida
from .pagamento import PagamentoRecusado


@login_required
def novo(request):
    if not hasattr(request.user, 'perfil'):
        messages.info(request, 'Complete seu endereço para continuar a compra.')
        return redirect('perfil:dados')

    carrinho = Carrinho(request.session)
    itens = carrinho.itens()
    if not itens:
        return redirect('carrinho:ver')
    if request.method != 'POST':
        return render(request, 'pedido/novo.html', {'itens': itens, 'total': somar(itens)})

    try:
        pedido = servicos.criar(request.user, itens)
    except EstoqueInsuficiente as erro:
        messages.error(request, erro)
        return redirect('carrinho:ver')
    carrinho.esvaziar()
    return redirect(pedido)


@method_decorator(login_required, name='dispatch')
class ListaDePedidos(ListView):
    template_name = 'pedido/lista.html'
    context_object_name = 'pedidos'
    paginate_by = 10

    def get_queryset(self):
        return self.request.user.pedidos.prefetch_related('itens')


@login_required
def detalhe(request, pk):
    pedidos = request.user.pedidos.prefetch_related('itens__variacao__produto')
    contexto = {'pedido': get_object_or_404(pedidos, pk=pk), 'form': PagamentoForm()}
    return render(request, 'pedido/detalhe.html', contexto)


@login_required
@require_POST
def pagar(request, pk):
    form = PagamentoForm(request.POST)
    if not form.is_valid():
        messages.error(request, 'Escolha um dos cartões de teste.')
        return redirect('pedido:detalhe', pk)
    return _executar(
        request,
        pk,
        lambda: servicos.pagar(pk, form.cleaned_data['cartao']),
        'Pagamento aprovado. Obrigado pela compra!',
    )


@login_required
@require_POST
def cancelar(request, pk):
    return _executar(request, pk, lambda: servicos.cancelar(pk), 'O pedido foi cancelado.')


@login_required
@require_POST
def confirmar_entrega(request, pk):
    return _executar(
        request,
        pk,
        lambda: servicos.confirmar_entrega(pk),
        'Entrega confirmada. Você já pode avaliar os produtos.',
    )


def _executar(request, pk, acao, sucesso):
    pedido = get_object_or_404(Pedido, pk=pk, usuario=request.user)
    try:
        acao()
        messages.success(request, sucesso)
    except (TransicaoInvalida, PagamentoRecusado, servicos.PrazoEncerrado) as erro:
        messages.error(request, erro)
    return redirect(pedido)
