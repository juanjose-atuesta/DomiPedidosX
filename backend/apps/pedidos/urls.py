from django.urls import path

from .views import (
    PedidoCancelarView,
    PedidoDetalleView,
    PedidoFiltrosView,
    PedidoCotizarView,
    PedidoEstadoView,
    PedidoListCreateView,
    PedidoRechazarView,
    PedidoUbicacionView,
)

urlpatterns = [
    path("", PedidoListCreateView.as_view(), name="pedido_list_create"),
    path("cotizar/", PedidoCotizarView.as_view(), name="pedido_cotizar"),
    path("filtros/", PedidoFiltrosView.as_view(), name="pedido_filtros"),
    path("<int:pk>/", PedidoDetalleView.as_view(), name="pedido_detalle"),
    path("<int:pk>/estado/", PedidoEstadoView.as_view(), name="pedido_estado"),
    path("<int:pk>/cancelar/", PedidoCancelarView.as_view(), name="pedido_cancelar"),
    path("<int:pk>/rechazar/", PedidoRechazarView.as_view(), name="pedido_rechazar"),
        path("<int:pk>/ubicacion/", PedidoUbicacionView.as_view(), name="pedido_ubicacion"),
]
