from django.urls import path

from . import views

app_name = 'produto'

urlpatterns = [
    path('', views.ListaDeProdutos.as_view(), name='lista'),
    path('produto/<slug:slug>/', views.DetalheDoProduto.as_view(), name='detalhe'),
]
