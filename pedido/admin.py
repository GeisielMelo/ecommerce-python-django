from django.contrib import admin, messages

from produto.dinheiro import em_reais

from . import servicos
from .models import ItemPedido, Pedido, TransicaoInvalida


class SomenteLeitura:
    def has_add_permission(self, request, obj=None):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


class ItemPedidoInline(SomenteLeitura, admin.TabularInline):
    model = ItemPedido
    fields = ['descricao', 'preco', 'quantidade']


@admin.register(Pedido)
class PedidoAdmin(SomenteLeitura, admin.ModelAdmin):
    inlines = [ItemPedidoInline]
    list_display = ['__str__', 'usuario', 'status', 'valor', 'criado_em']
    list_filter = ['status', 'criado_em']
    list_select_related = ['usuario']
    search_fields = ['=id', 'usuario__username', 'usuario__email']
    actions = ['marcar_como_enviado', 'cancelar']

    def get_queryset(self, request):
        return super().get_queryset(request).prefetch_related('itens')

    def has_gerenciar_permission(self, request):
        return request.user.has_perm('pedido.change_pedido')

    @admin.display(description='total')
    def valor(self, pedido):
        return em_reais(pedido.total)

    @admin.action(description='Marcar como enviado', permissions=['gerenciar'])
    def marcar_como_enviado(self, request, pedidos):
        self._executar(request, pedidos, servicos.enviar)

    @admin.action(description='Cancelar e devolver o dinheiro', permissions=['gerenciar'])
    def cancelar(self, request, pedidos):
        self._executar(request, pedidos, servicos.cancelar)

    def _executar(self, request, pedidos, acao):
        for pedido in pedidos:
            try:
                acao(pedido.pk)
                self.message_user(request, f'{pedido} atualizado.')
            except TransicaoInvalida as erro:
                self.message_user(request, str(erro), messages.ERROR)
