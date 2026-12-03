from django.urls import path

from .views import OcupacionCocinaView, VentasProductoCategoriaView, VentasSedeZonaView, EntregasCancelacionesDiaView, DesempenoRepartidoresView

urlpatterns = [
    path("ventas-sede-zona/", VentasSedeZonaView.as_view(), name="reporte_ventas_sede_zona"),
     path(
        "ventas-producto-categoria/",
        VentasProductoCategoriaView.as_view(),
        name="reporte_ventas_producto_categoria",
    ),
    path("ocupacion-cocina/", OcupacionCocinaView.as_view(), name="reporte_ocupacion_cocina"),
     path(
        "entregas-cancelaciones-dia/",
        EntregasCancelacionesDiaView.as_view(),
        name="reporte_entregas_cancelaciones_dia",
    ),
    path(
        "desempeno-repartidores/",
        DesempenoRepartidoresView.as_view(),
        name="reporte_desempeno_repartidores",
    ),
]