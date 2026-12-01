from rest_framework import serializers, status
from rest_framework.response import Response
from rest_framework.views import APIView
from .alterna import sede_alterna_mas_cercana
from .capacidad import MENSAJE_CAPACIDAD_LLENA

from apps.core.permissions import (
    EsAdmin,
    EsCliente,
    EsCocina,
    EsOperador,
    EsRepartidor,
    exigir_gestion_sede,
    exigir_negocio,
    exigir_operacion_sede,
)
from apps.usuarios.models import Rol

from .models import Pedido
from .serializers import (
    CambioEstadoSerializer,
    CancelarPedidoSerializer,
    RechazarPedidoSerializer,
    PedidoCreateSerializer,
    PedidoDetalleSerializer,
    PedidoFiltroSerializer,
    PedidoSerializer,
    UbicacionRepartidorSerializer,  
)
from .services import (
    RELACIONES_PEDIDO,
    cambiar_estado_pedido,
    cancelar_pedido,
    cotizar_pedido,
    crear_pedido,
    filtrar_pedidos,
    opciones_busqueda_pedidos,
    pedidos_visibles_para,
    rechazar_pedido,
    registrar_ubicacion_repartidor,
)

PERMISO_CREAR = EsCliente | EsOperador | EsAdmin
PERMISO_OPERACION = EsCocina | EsOperador | EsRepartidor | EsAdmin
PERMISO_CONSULTA = EsCliente | PERMISO_OPERACION


def _validar_filtros_del_negocio(usuario, datos):
    """La zona y el repartidor filtrados deben ser del negocio del usuario."""
    from apps.cobertura.models import ZonaCobertura
    from apps.usuarios.models import User

    errores = {}
    if "zona" in datos and not ZonaCobertura.objects.filter(
        pk=datos["zona"], sede__negocio_id=usuario.negocio_id
    ).exists():
        errores["zona"] = "La zona no pertenece a tu negocio."
    if "repartidor" in datos and not User.objects.filter(
        pk=datos["repartidor"], negocio_id=usuario.negocio_id
    ).exists():
        errores["repartidor"] = "El repartidor no pertenece a tu negocio."
    if errores:
        raise serializers.ValidationError(errores)


class PedidoFiltrosView(APIView):
    """Opciones para la búsqueda de pedidos: sedes, zonas y repartidores del negocio."""

    permission_classes = [PERMISO_OPERACION]

    def get(self, request):
        exigir_negocio(request.user)
        return Response(opciones_busqueda_pedidos(request.user))


class PedidoDetalleView(APIView):
    """Pedido con productos, dirección, historial de estados y motivo de cancelación."""

    permission_classes = [PERMISO_CONSULTA]

    def get(self, request, pk):
        pedido = (
            pedidos_visibles_para(request.user)
            .select_related(*RELACIONES_PEDIDO)
            .prefetch_related("detalles__opciones", "historial__cambiado_por")
            .filter(pk=pk)
            .first()
        )
        if pedido is None:
            return Response(
                {"detail": "Pedido no encontrado."}, status=status.HTTP_404_NOT_FOUND
            )
        return Response(PedidoDetalleSerializer(pedido).data)


class PedidoListCreateView(APIView):
    def get_permissions(self):
        if self.request.method == "POST":
            return [PERMISO_CREAR()]
        return [PERMISO_CONSULTA()]

    def get(self, request):
        filtros = PedidoFiltroSerializer(data=request.query_params)
        filtros.is_valid(raise_exception=True)
        datos = filtros.validated_data

        if request.user.rol != Rol.CLIENTE:
            if "sede" in datos:
                exigir_operacion_sede(request.user, datos["sede"])
            _validar_filtros_del_negocio(request.user, datos)

        pedidos = filtrar_pedidos(
            pedidos_visibles_para(request.user)
            .select_related(*RELACIONES_PEDIDO)
            .prefetch_related("detalles__opciones"),
            datos,
        )
        return Response(PedidoSerializer(pedidos, many=True).data)

    def post(self, request):
        serializer = PedidoCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        datos = dict(serializer.validated_data)
        detalles = datos.pop("detalles")
        sede = datos.pop("sede")
        cliente = datos.pop("cliente", None)

        if request.user.rol == Rol.CLIENTE:
            # Un cliente siempre compra a su nombre.
            cliente = request.user
        else:
            exigir_gestion_sede(request.user, sede)

        try:
            pedido = crear_pedido(
                sede=sede,
                detalles=detalles,
                cliente=cliente,
                creado_por=request.user,
                **datos,
            )
        except ValueError as exc:
            raise serializers.ValidationError({"detail": str(exc)})

        return Response(
            PedidoSerializer(pedido).data,
            status=status.HTTP_201_CREATED,
        )


class PedidoEstadoView(APIView):
    permission_classes = [PERMISO_OPERACION]

    def patch(self, request, pk):
        # Para un repartidor, un pedido que no puede ver es como si no existiera.
        pedidos = (
            pedidos_visibles_para(request.user)
            if request.user.rol == Rol.REPARTIDOR
            else Pedido.objects
        )
        pedido = pedidos.filter(pk=pk).first()
        if pedido is None:
            return Response(
                {"detail": "Pedido no encontrado."},
                status=status.HTTP_404_NOT_FOUND,
            )

        exigir_operacion_sede(request.user, pedido.sede_id)

        serializer = CambioEstadoSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            pedido = cambiar_estado_pedido(
                pedido.pk,
                usuario=request.user,
                **serializer.validated_data,
            )
        except ValueError as exc:
            return Response(
                {"detail": str(exc)}, status=status.HTTP_400_BAD_REQUEST
            )

        return Response(PedidoSerializer(pedido).data)


def _sede_alterna_json(alterna):
    sede = alterna["sede"]
    cotizacion = alterna["cotizacion"]
    zona = cotizacion["zona"]
    distancia = alterna["distancia_km"]
    return {
        "id": str(sede.pk),
        "nombre": sede.nombre,
        "direccion": sede.direccion,
        "distancia_km": None if distancia is None else round(distancia, 1),
        "zona": zona.nombre if zona else None,
        "costo_domicilio": f"{cotizacion['costo_domicilio']:.2f}",
        "total": f"{cotizacion['total']:.2f}",
        "tiempo_estimado_min": cotizacion["tiempo_estimado_min"],
    }

class PedidoCotizarView(APIView):
    """Desglose del pedido antes de confirmarlo (HU-5.2).

    Recibe lo mismo que la creación y responde subtotal, descuento de la
    promoción, costo de domicilio según la zona y total, más los problemas
    que impedirían confirmarlo (sede cerrada, fuera de cobertura, mínimo...).
    """

    permission_classes = [PERMISO_CREAR]

    def post(self, request):
        serializer = PedidoCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        datos = serializer.validated_data
        if request.user.rol != Rol.CLIENTE:
            exigir_gestion_sede(request.user, datos["sede"])

        try:
            cotizacion = cotizar_pedido(
                sede=datos["sede"],
                detalles=datos["detalles"],
                tipo=datos["tipo"],
                entrega_lat=datos.get("entrega_lat"),
                entrega_lng=datos.get("entrega_lng"),
                codigo_promocion=datos.get("codigo_promocion", ""),
                promocion_id=datos.get("promocion_id"),
            )
        except ValueError as exc:
            raise serializers.ValidationError({"detail": str(exc)})

        zona = cotizacion["zona"]
        promocion = cotizacion["promocion"]
        capacidad_llena = MENSAJE_CAPACIDAD_LLENA in cotizacion["problemas"]
        sede_alterna = None
        if capacidad_llena:
            alterna = sede_alterna_mas_cercana(
                datos["sede"],
                detalles=datos["detalles"],
                tipo=datos["tipo"],
                entrega_lat=datos.get("entrega_lat"),
                entrega_lng=datos.get("entrega_lng"),
                codigo_promocion=datos.get("codigo_promocion", ""),
                promocion_id=datos.get("promocion_id"),
            )
            if alterna:
                sede_alterna = _sede_alterna_json(alterna)
        return Response(
            {
                "subtotal": f"{cotizacion['subtotal']:.2f}",
                "descuento": f"{cotizacion['descuento']:.2f}",
                "costo_domicilio": f"{cotizacion['costo_domicilio']:.2f}",
                "total": f"{cotizacion['total']:.2f}",
                "tiempo_estimado_min": cotizacion["tiempo_estimado_min"],
                "zona": zona
                and {
                    "id": str(zona.pk),
                    "nombre": zona.nombre,
                    "pedido_minimo": f"{zona.pedido_minimo:.2f}",
                    "tiempo_estimado_min": zona.tiempo_estimado_min,
                },
                "promocion": promocion
                and {
                    "id": str(promocion.pk),
                    "nombre": promocion.nombre,
                    "codigo": promocion.codigo,
                },
                "error_promocion": cotizacion["error_promocion"],
                "problemas": cotizacion["problemas"],
                "puede_confirmar": not cotizacion["problemas"],
                "capacidad_llena": capacidad_llena,
                "sede_alterna": sede_alterna,
            }
        )


class PedidoCancelarView(APIView):
    """El cliente cancela su propio pedido mientras está en Recibido (HU-5.6)."""

    permission_classes = [EsCliente]

    def post(self, request, pk):
        if not Pedido.objects.filter(pk=pk, cliente=request.user).exists():
            return Response(
                {"detail": "Pedido no encontrado."},
                status=status.HTTP_404_NOT_FOUND,
            )
        serializer = CancelarPedidoSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            pedido = cancelar_pedido(
                pk, usuario=request.user, motivo=serializer.validated_data["motivo"]
            )
        except ValueError as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
        return Response(PedidoSerializer(pedido).data)


class PedidoRechazarView(APIView):
    """El operador rechaza un pedido entrante con motivo obligatorio (HU-6.2).

    Aceptarlo es pasarlo a `en_preparacion` con PATCH /pedidos/{id}/estado/.
    """

    permission_classes = [EsOperador | EsAdmin]

    def post(self, request, pk):
        pedido = Pedido.objects.filter(pk=pk).first()
        if pedido is None:
            return Response(
                {"detail": "Pedido no encontrado."},
                status=status.HTTP_404_NOT_FOUND,
            )
        exigir_gestion_sede(request.user, pedido.sede_id)
        serializer = RechazarPedidoSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            pedido = rechazar_pedido(
                pk, usuario=request.user, motivo=serializer.validated_data["motivo"]
            )
        except ValueError as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
        return Response(PedidoSerializer(pedido).data)

class PedidoUbicacionView(APIView):
    """El repartidor comparte su ubicación mientras entrega (HU-7.7)."""

    permission_classes = [EsRepartidor]

    def post(self, request, pk):
        if not Pedido.objects.filter(pk=pk, repartidor=request.user).exists():
            return Response({"detail": "Pedido no encontrado."}, status=status.HTTP_404_NOT_FOUND)
        serializer = UbicacionRepartidorSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            registrar_ubicacion_repartidor(pk, usuario=request.user, **serializer.validated_data)
        except ValueError as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
        return Response(status=status.HTTP_204_NO_CONTENT)