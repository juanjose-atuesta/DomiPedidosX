from django.urls import path

from .views import OcupacionCocinaView, VentasSedeZonaView

urlpatterns = [
    path("ventas-sede-zona/", VentasSedeZonaView.as_view(), name="reporte_ventas_sede_zona"),
    path("ocupacion-cocina/", OcupacionCocinaView.as_view(), name="reporte_ocupacion_cocina"),
]