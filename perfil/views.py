from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.shortcuts import redirect, render

from .forms import CadastroForm, PerfilForm, UsuarioForm


def cadastrar(request):
    if request.user.is_authenticated:
        return redirect('perfil:dados')
    formularios = [CadastroForm(request.POST or None), PerfilForm(request.POST or None)]
    if request.method == 'POST' and _todos_validos(formularios):
        login(request, _salvar(*formularios))
        messages.success(request, 'Sua conta foi criada.')
        return redirect('carrinho:ver')
    return render(request, 'conta/cadastro.html', {'formularios': formularios})


@login_required
def dados(request):
    perfil = getattr(request.user, 'perfil', None)
    formularios = [
        UsuarioForm(request.POST or None, instance=request.user),
        PerfilForm(request.POST or None, instance=perfil),
    ]
    if request.method == 'POST' and _todos_validos(formularios):
        _salvar(*formularios)
        messages.success(request, 'Seus dados foram salvos.')
        return redirect('perfil:dados')
    return render(request, 'conta/dados.html', {'formularios': formularios})


def _todos_validos(formularios):
    return all([formulario.is_valid() for formulario in formularios])


@transaction.atomic
def _salvar(usuario_form, perfil_form):
    usuario = usuario_form.save()
    perfil_form.instance.usuario = usuario
    perfil_form.save()
    return usuario
