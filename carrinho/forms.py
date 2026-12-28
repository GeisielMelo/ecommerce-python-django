from django import forms

from produto.models import Variacao


class EscolhaForm(forms.Form):
    variacao = forms.ModelChoiceField(Variacao.objects.filter(produto__ativo=True))
    quantidade = forms.IntegerField(min_value=0, max_value=99)
