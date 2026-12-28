from django.db.models import Avg
from django.views.generic import DetailView, ListView

from .models import Produto


class ListaDeProdutos(ListView):
    template_name = 'produto/lista.html'
    context_object_name = 'produtos'
    paginate_by = 8

    def get_queryset(self):
        self.termo = self.request.GET.get('termo', '').strip()
        return Produto.objects.a_venda().buscar(self.termo)

    def get_context_data(self, **kwargs):
        return super().get_context_data(termo=self.termo, **kwargs)


class DetalheDoProduto(DetailView):
    queryset = Produto.objects.a_venda()
    template_name = 'produto/detalhe.html'

    def get_context_data(self, **kwargs):
        avaliacoes = self.object.avaliacoes.select_related('usuario')
        return super().get_context_data(
            avaliacoes=avaliacoes,
            nota_media=avaliacoes.aggregate(media=Avg('nota'))['media'],
            **kwargs,
        )
