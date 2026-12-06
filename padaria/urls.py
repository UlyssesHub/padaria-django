from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

admin.site.site_header = "Padaria Pão e Lar"
admin.site.site_title = "Administração da padaria"
admin.site.index_title = "Gestão da padaria"

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("core.urls")),
    path("cardapio/", include("catalogo.urls")),
    path("carrinho/", include("carrinho.urls")),
    path("conta/", include("contas.urls")),
    path("", include("pedidos.urls")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
