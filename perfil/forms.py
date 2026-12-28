import re

from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

from .models import Perfil


class DadosDoUsuarioMixin(forms.ModelForm):
    first_name = forms.CharField(label='Nome', max_length=150)
    last_name = forms.CharField(label='Sobrenome', max_length=150)
    email = forms.EmailField(label='E-mail')

    def clean_email(self):
        email = self.cleaned_data['email'].lower()
        if User.objects.filter(email__iexact=email).exclude(pk=self.instance.pk).exists():
            raise forms.ValidationError('Este e-mail já tem cadastro.')
        return email


class CadastroForm(DadosDoUsuarioMixin, UserCreationForm):
    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'email', 'username']


class UsuarioForm(DadosDoUsuarioMixin):
    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'email']


class SomenteNumerosField(forms.CharField):
    def to_python(self, value):
        return re.sub(r'\D', '', super().to_python(value))


class PerfilForm(forms.ModelForm):
    cpf = SomenteNumerosField(label='CPF')
    cep = SomenteNumerosField(label='CEP')

    class Meta:
        model = Perfil
        fields = [
            'cpf',
            'cep',
            'endereco',
            'numero',
            'complemento',
            'bairro',
            'cidade',
            'estado',
        ]
