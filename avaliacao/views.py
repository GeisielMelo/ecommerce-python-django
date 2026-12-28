from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from produto.models import Produto

from .forms import AvaliacaoForm
from .models import Avaliacao, recebeu


@login_required
def avaliar(request, slug):
    produto = get_object_or_404(Produto, slug=slug)
    if not recebeu(request.user, produto):
        messages.error(request, 'Só quem comprou e recebeu o produto pode avaliar.')
        return redirect(produto)

    avaliacao = Avaliacao.objects.filter(produto=produto, usuario=request.user).first()
    form = AvaliacaoForm(
        request.POST or None,
        instance=avaliacao or Avaliacao(produto=produto, usuario=request.user),
    )
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Sua avaliação foi publicada.')
        return redirect(produto)
    return render(request, 'avaliacao/avaliar.html', {'produto': produto, 'form': form})
