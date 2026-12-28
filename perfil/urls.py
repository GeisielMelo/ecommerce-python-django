from django.contrib.auth import views as auth
from django.urls import path, reverse_lazy

from . import views

app_name = 'perfil'

urlpatterns = [
    path(
        'entrar/',
        auth.LoginView.as_view(template_name='conta/entrar.html', redirect_authenticated_user=True),
        name='entrar',
    ),
    path('sair/', auth.LogoutView.as_view(), name='sair'),
    path('cadastro/', views.cadastrar, name='cadastrar'),
    path('dados/', views.dados, name='dados'),
    path(
        'senha/',
        auth.PasswordChangeView.as_view(
            template_name='conta/senha.html', success_url=reverse_lazy('perfil:dados')
        ),
        name='senha',
    ),
]
