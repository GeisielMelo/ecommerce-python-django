from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

admin.site.site_header = admin.site.site_title = 'Smart E-com'

urlpatterns = [
    path('', include('produto.urls')),
    path('produto/', include('avaliacao.urls')),
    path('carrinho/', include('carrinho.urls')),
    path('pedidos/', include('pedido.urls')),
    path('conta/', include('perfil.urls')),
    path('admin/', admin.site.urls),
    *static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT),
]
