from datetime import datetime, time, timedelta
from decimal import Decimal

from django.db.models import Count, Sum, Min
from django.utils import timezone

from apps.cobertura.models import ZonaCobertura
from apps.pedidos.capacidad import verificar_capacidad_sede
from apps.pedidos.models import DetallePedido, EstadoPedido, Pedido, HistorialEstado
from apps.sedes.models import Sede

from django.db.models import Q
from apps.usuarios.models import Rol, User

CERO = Decimal("0.00")


def _limites_del_periodo(desde, hasta):
    """Convierte las fechas (ambas incluidas) en un rango [inicio, fin) de la zona horaria local."""
    zona_horaria = timezone.get_current_timezone()
    inicio = timezone.make_aware(datetime.combine(desde, time.min), zona_horaria)
    fin = timezone.make_aware(datetime.combine(hasta + timedelta(days=1), time.min), zona_horaria)
    return inicio, fin


def ventas_por_sede_y_zona(negocio, desde, hasta):
    """Pedidos y valor vendido de cada sede y cada zona del negocio en el período (HU-10.5).

    Excluye los pedidos cancelados. Lista todas las sedes y zonas del negocio,
    incluso las que no vendieron nada, y agrupa aparte los pedidos sin zona
    (por ejemplo, los de recogida en la sede).
    """
    inicio, fin = _limites_del_periodo(desde, hasta)
    filas = (
        Pedido.objects.filter(sede__negocio=negocio, creado_en__gte=inicio, creado_en__lt=fin)
        .exclude(estado=EstadoPedido.CANCELADO)
        .values("sede_id", "zona_id")
        .annotate(numero_pedidos=Count("id"), valor_vendido=Sum("total"))
    )
    ventas = {(f["sede_id"], f["zona_id"]): f for f in filas}

    def dato(sede_id, zona_id):
        fila = ventas.get((sede_id, zona_id))
        return {
            "numero_pedidos": fila["numero_pedidos"] if fila else 0,
            "valor_vendido": fila["valor_vendido"] if fila else CERO,
        }

    zonas_por_sede = {}
    for zona in ZonaCobertura.objects.filter(sede__negocio=negocio).order_by("nombre"):
        zonas_por_sede.setdefault(zona.sede_id, []).append(zona)

    sedes = []
    for sede in Sede.objects.filter(negocio=negocio).order_by("nombre"):
        zonas = [
            {"zona_id": str(z.id), "zona_nombre": z.nombre, **dato(sede.id, z.id)}
            for z in zonas_por_sede.get(sede.id, [])
        ]
        sin_zona = dato(sede.id, None)
        if sin_zona["numero_pedidos"]:
            zonas.append({"zona_id": None, "zona_nombre": "Sin zona", **sin_zona})
        sedes.append(
            {
                "sede_id": str(sede.id),
                "sede_nombre": sede.nombre,
                "numero_pedidos": sum(z["numero_pedidos"] for z in zonas),
                "valor_vendido": sum((z["valor_vendido"] for z in zonas), CERO),
                "zonas": zonas,
            }
        )

    return {
        "desde": desde,
        "hasta": hasta,
        "total_pedidos": sum(s["numero_pedidos"] for s in sedes),
        "total_vendido": sum((s["valor_vendido"] for s in sedes), CERO),
        "sedes": sedes,
    }

def ventas_por_producto_y_categoria(negocio, desde, hasta):
    """Cantidad vendida y valor vendido de cada producto, agrupado por categoría (HU-10.4).

    Excluye los pedidos cancelados. El valor es el de las líneas del pedido
    (producto con sus opciones), sin domicilio ni descuentos. Dentro de cada
    categoría los productos van del más al menos vendido.
    """
    inicio, fin = _limites_del_periodo(desde, hasta)
    filas = (
        DetallePedido.objects.filter(
            pedido__sede__negocio=negocio,
            pedido__creado_en__gte=inicio,
            pedido__creado_en__lt=fin,
        )
        .exclude(pedido__estado=EstadoPedido.CANCELADO)
        .values(
            "producto_id",
            "producto__nombre",
            "producto__categoria_id",
            "producto__categoria__nombre",
        )
        .annotate(cantidad_vendida=Sum("cantidad"), valor_vendido=Sum("subtotal"))
        .order_by("-cantidad_vendida", "producto__nombre")
    )

    categorias = {}
    for fila in filas:
        clave = fila["producto__categoria_id"]
        categoria = categorias.setdefault(
            clave,
            {
                "categoria_id": str(clave) if clave else None,
                "categoria_nombre": fila["producto__categoria__nombre"] or "Sin categoría",
                "cantidad_vendida": 0,
                "valor_vendido": CERO,
                "productos": [],
            },
        )
        categoria["productos"].append(
            {
                "producto_id": str(fila["producto_id"]),
                "producto_nombre": fila["producto__nombre"],
                "cantidad_vendida": fila["cantidad_vendida"],
                "valor_vendido": fila["valor_vendido"],
            }
        )
        categoria["cantidad_vendida"] += fila["cantidad_vendida"]
        categoria["valor_vendido"] += fila["valor_vendido"]

    # "Sin categoría" siempre al final; el resto por nombre.
    lista = sorted(
        categorias.values(),
        key=lambda c: (c["categoria_id"] is None, c["categoria_nombre"]),
    )

    return {
        "desde": desde,
        "hasta": hasta,
        "total_cantidad": sum(c["cantidad_vendida"] for c in lista),
        "total_vendido": sum((c["valor_vendido"] for c in lista), CERO),
        "categorias": lista,
    }

def ocupacion_cocina_sedes(negocio, momento=None):
    """Ocupación de la cocina de cada sede activa del negocio en este momento (HU-10.3).

    Ocupación = pedidos en curso sobre el tope de la franja actual (o el tope
    general de la sede si no hay franja). Si la sede no tiene tope, el
    porcentaje es None. `en_alerta` usa el porcentaje configurado por el negocio.
    """
    momento = momento or timezone.now()
    alerta = negocio.porcentaje_alerta_capacidad
    filas = []
    for sede in Sede.objects.filter(negocio=negocio, activa=True).order_by("nombre"):
        capacidad = verificar_capacidad_sede(sede, momento)
        porcentaje = None
        if capacidad.tope:
            porcentaje = round(capacidad.en_curso * 100 / capacidad.tope)
        filas.append(
            {
                "sede_id": str(sede.id),
                "sede_nombre": sede.nombre,
                "tope": capacidad.tope,
                "en_curso": capacidad.en_curso,
                "porcentaje": porcentaje,
                "en_alerta": porcentaje is not None and porcentaje >= alerta,
            }
        )
    return {"actualizado_en": momento, "porcentaje_alerta": alerta, "sedes": filas}

def entregas_y_cancelaciones_del_dia(negocio, sede_id=None, dia=None):
    """Tiempo promedio de entrega y cancelaciones de los pedidos del día (HU-10.2)."""
    dia = dia or timezone.localdate()
    inicio, fin = _limites_del_periodo(dia, dia)
    pedidos = Pedido.objects.filter(
        sede__negocio=negocio, creado_en__gte=inicio, creado_en__lt=fin
    )
    if sede_id:
        pedidos = pedidos.filter(sede_id=sede_id)

    total = pedidos.count()
    cancelados = pedidos.filter(estado=EstadoPedido.CANCELADO).count()

    # Un pedido entregado = una fila: cuándo se creó y cuándo se entregó por primera vez.
    entregas = (
        HistorialEstado.objects.filter(pedido__in=pedidos, estado=EstadoPedido.ENTREGADO)
        .values("pedido_id", "pedido__creado_en")
        .annotate(entregado_en=Min("fecha_hora"))
    )
    duraciones = [
        (e["entregado_en"] - e["pedido__creado_en"]).total_seconds() / 60 for e in entregas
    ]
    promedio = round(sum(duraciones) / len(duraciones), 1) if duraciones else None

    return {
        "fecha": dia,
        "total_pedidos": total,
        "entregados": len(duraciones),
        "tiempo_promedio_entrega_min": promedio,
        "cancelados": cancelados,
        "porcentaje_cancelacion": round(cancelados * 100 / total, 1) if total else None,
    }



def desempeno_repartidores(negocio, desde, hasta):
    """Pedidos entregados y tiempo promedio de entrega de cada repartidor en el período (HU-10.6).

    Solo cuenta pedidos en estado "entregado". El tiempo va en minutos, desde la
    confirmación del pedido hasta su primera entrega (igual que en la HU-10.2).
    Lista a los repartidores activos del negocio, incluso sin entregas, y a los
    desactivados que sí entregaron en el período. Van primero los que más entregaron.
    """
    inicio, fin = _limites_del_periodo(desde, hasta)
    entregas = (
        Pedido.objects.filter(
            sede__negocio=negocio,
            estado=EstadoPedido.ENTREGADO,
            repartidor__isnull=False,
            creado_en__gte=inicio,
            creado_en__lt=fin,
        )
        .annotate(
            entregado_en=Min(
                "historial__fecha_hora", filter=Q(historial__estado=EstadoPedido.ENTREGADO)
            )
        )
        .values("repartidor_id", "creado_en", "entregado_en")
    )

    por_repartidor = {}
    for entrega in entregas:
        datos = por_repartidor.setdefault(entrega["repartidor_id"], {"entregados": 0, "minutos": []})
        datos["entregados"] += 1
        if entrega["entregado_en"]:
            duracion = entrega["entregado_en"] - entrega["creado_en"]
            datos["minutos"].append(duracion.total_seconds() / 60)

    repartidores = (
        User.objects.filter(rol=Rol.REPARTIDOR)
        .filter(Q(negocio=negocio, is_active=True) | Q(id__in=por_repartidor.keys()))
        .prefetch_related("sedes_asignadas__sede")
    )

    def promedio(minutos):
        return round(sum(minutos) / len(minutos), 1) if minutos else None

    filas = []
    todos_los_minutos = []
    for repartidor in repartidores:
        datos = por_repartidor.get(repartidor.id, {"entregados": 0, "minutos": []})
        todos_los_minutos += datos["minutos"]
        filas.append(
            {
                "repartidor_id": str(repartidor.id),
                "repartidor_nombre": repartidor.nombre_completo,
                "activo": repartidor.is_active,
                "sedes": sorted(a.sede.nombre for a in repartidor.sedes_asignadas.all()),
                "pedidos_entregados": datos["entregados"],
                "tiempo_promedio_entrega_min": promedio(datos["minutos"]),
            }
        )
    filas.sort(key=lambda f: (-f["pedidos_entregados"], f["repartidor_nombre"]))

    return {
        "desde": desde,
        "hasta": hasta,
        "total_entregados": sum(f["pedidos_entregados"] for f in filas),
        "tiempo_promedio_entrega_min": promedio(todos_los_minutos),
        "repartidores": filas,
    }