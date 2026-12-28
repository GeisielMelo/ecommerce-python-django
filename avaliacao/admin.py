from django.contrib import admin

from .models import Avaliacao


@admin.register(Avaliacao)
class AvaliacaoAdmin(admin.ModelAdmin):
    list_display = ['produto', 'usuario', 'nota', 'criada_em']
    list_filter = ['nota']
    list_select_related = ['produto', 'usuario']
    readonly_fields = ['produto', 'usuario', 'nota', 'comentario']

    def has_add_permission(self, request):
        return False
