from rest_framework.response import Response
from rest_framework.views import APIView

from rest_framework.exceptions import ValidationError
from apps.sedes.models import Sede

from apps.core.permissions import EsAdmin, exigir_negocio

from .serializers import PeriodoSerializer, SedeOpcionalSerializer
from .services import ocupacion_cocina_sedes, ventas_por_producto_y_categoria, ventas_por_sede_y_zona, entregas_y_cancelaciones_del_dia,desempeno_repartidores


class VentasSedeZonaView(APIView):
    """El admin genera el reporte de ventas por sede y zona de su negocio (HU-10.5)."""

    permission_classes = [EsAdmin]

    def get(self, request):
        negocio = exigir_negocio(request.user)
        periodo = PeriodoSerializer(data=request.query_params)
        periodo.is_valid(raise_exception=True)
        reporte = ventas_por_sede_y_zona(negocio, **periodo.validated_data)
        return Response(reporte)

class OcupacionCocinaView(APIView):
    """El admin ve la ocupación de la cocina de cada sede activa de su negocio (HU-10.3)."""

    permission_classes = [EsAdmin]

    def get(self, request):
        negocio = exigir_negocio(request.user)
        return Response(ocupacion_cocina_sedes(negocio))

class VentasProductoCategoriaView(APIView):
    """El admin genera el reporte de ventas por producto y categoría de su negocio (HU-10.4)."""

    permission_classes = [EsAdmin]

    def get(self, request):
        negocio = exigir_negocio(request.user)
        periodo = PeriodoSerializer(data=request.query_params)
        periodo.is_valid(raise_exception=True)
        reporte = ventas_por_producto_y_categoria(negocio, **periodo.validated_data)
        return Response(reporte)

class EntregasCancelacionesDiaView(APIView):
    """El admin ve el tiempo promedio de entrega y las cancelaciones del día (HU-10.2)."""

    permission_classes = [EsAdmin]

    def get(self, request):
        negocio = exigir_negocio(request.user)
        filtro = SedeOpcionalSerializer(data=request.query_params)
        filtro.is_valid(raise_exception=True)
        sede_id = filtro.validated_data.get("sede")
        if sede_id and not Sede.objects.filter(negocio=negocio, id=sede_id).exists():
            raise ValidationError({"sede": "La sede no pertenece a tu negocio."})
        return Response(entregas_y_cancelaciones_del_dia(negocio, sede_id=sede_id))



class DesempenoRepartidoresView(APIView):
    """El admin genera el reporte de desempeño de repartidores de su negocio (HU-10.6)."""

    permission_classes = [EsAdmin]

    def get(self, request):
        negocio = exigir_negocio(request.user)
        periodo = PeriodoSerializer(data=request.query_params)
        periodo.is_valid(raise_exception=True)
        return Response(desempeno_repartidores(negocio, **periodo.validated_data))