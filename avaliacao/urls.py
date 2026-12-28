from django.urls import path

from . import views

app_name = 'avaliacao'

urlpatterns = [path('<slug:slug>/avaliar/', views.avaliar, name='avaliar')]
