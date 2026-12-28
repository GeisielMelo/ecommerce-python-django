from django.urls import path

from . import views

app_name = 'pedido'

urlpatterns = [
    path('', views.ListaDePedidos.as_view(), name='lista'),
    path('novo/', views.novo, name='novo'),
    path('<int:pk>/', views.detalhe, name='detalhe'),
    path('<int:pk>/pagar/', views.pagar, name='pagar'),
    path('<int:pk>/cancelar/', views.cancelar, name='cancelar'),
    path('<int:pk>/recebido/', views.confirmar_entrega, name='confirmar_entrega'),
]
