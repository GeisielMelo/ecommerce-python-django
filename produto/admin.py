from django import forms
from django.contrib import admin
from django.core.files.uploadedfile import UploadedFile

from .imagem import reduzir
from .models import Produto, Variacao


class ProdutoForm(forms.ModelForm):
    def clean_imagem(self):
        imagem = self.cleaned_data['imagem']
        return reduzir(imagem) if isinstance(imagem, UploadedFile) else imagem


class VariacaoForm(forms.ModelForm):
    ajuste = forms.IntegerField(
        label='somar ao estoque', required=False, help_text='Use um número negativo para retirar.'
    )

    def clean_ajuste(self):
        ajuste = self.cleaned_data['ajuste'] or 0
        if self.instance.estoque + ajuste < 0:
            raise forms.ValidationError('O estoque não pode ficar negativo.')
        return ajuste

    def save(self, commit=True):
        self.instance.estoque += self.cleaned_data['ajuste']
        return super().save(commit)


class VariacaoInline(admin.TabularInline):
    model = Variacao
    form = VariacaoForm
    fields = ['nome', 'preco', 'preco_promocional', 'estoque', 'ajuste']
    readonly_fields = ['estoque']
    min_num = 1
    validate_min = True
    extra = 0


@admin.register(Produto)
class ProdutoAdmin(admin.ModelAdmin):
    form = ProdutoForm
    inlines = [VariacaoInline]
    list_display = ['nome', 'descricao_curta', 'ativo']
    list_filter = ['ativo']
    search_fields = ['nome']
    prepopulated_fields = {'slug': ['nome']}


@admin.register(Variacao)
class VariacaoAdmin(admin.ModelAdmin):
    form = VariacaoForm
    fields = ['produto', 'nome', 'preco', 'preco_promocional', 'estoque', 'ajuste']
    readonly_fields = ['produto', 'estoque']
    list_display = ['produto', 'nome', 'preco', 'preco_promocional', 'estoque']
    list_select_related = ['produto']
    ordering = ['estoque']
    search_fields = ['produto__nome', 'nome']

    def has_add_permission(self, request):
        return False
