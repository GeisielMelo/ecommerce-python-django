from django import forms

from .pagamento import CartaoDeTeste


class PagamentoForm(forms.Form):
    cartao = forms.ChoiceField(
        label='Cartão de teste',
        choices=CartaoDeTeste,
        initial=CartaoDeTeste.APROVADO,
        widget=forms.RadioSelect,
    )
