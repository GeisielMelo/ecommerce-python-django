from django.template import Library

from produto.dinheiro import em_reais

register = Library()
register.filter('reais', em_reais)
