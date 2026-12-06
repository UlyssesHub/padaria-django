from django.urls import path

from . import views

app_name = "pedidos"

urlpatterns = [
    path("pedidos/", views.meus_pedidos, name="meus_pedidos"),
    path("pedidos/finalizar/", views.finalizar, name="finalizar"),
    path("pedidos/<int:pk>/", views.detalhe, name="detalhe"),
    path("pedidos/<int:pk>/cancelar/", views.cancelar, name="cancelar"),
    path("painel/", views.painel, name="painel"),
    path("painel/pedidos/<int:pk>/avancar/", views.painel_avancar, name="painel_avancar"),
    path("painel/pedidos/<int:pk>/cancelar/", views.painel_cancelar, name="painel_cancelar"),
]
