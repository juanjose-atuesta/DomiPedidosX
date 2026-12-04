"""Pruebas funcionales de los flujos principales de DomiPedidosX.

A diferencia de las pruebas de cada app (una pieza a la vez), aquí cada prueba
sigue el recorrido completo de una persona llamando a la API en el mismo orden
que lo haría el frontend, y verifica el resultado final: estados, historial,
inventario, repartidor, notificaciones y reportes.

Cómo correrlas (desde backend/):
    pytest tests/flujos -v
    python manage.py test tests.flujos

Cada prueba crea sus propios datos y no depende del orden de ejecución.
Los IDs (FF-01...) son los de docs/pruebas/ (matriz de trazabilidad).
"""

import re
from datetime import timedelta
from decimal import Decimal

from django.core import mail
from django.urls import reverse
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APITestCase

from apps.core.datos_prueba import (
    CLAVE_PRUEBA,
    LAT_PRUEBA,
    LNG_PRUEBA,
    auth_prueba,
    crear_usuario_prueba,
    habilitar_sede_para_pedidos,
    negocio_prueba,
    producto_en_sede,
)
from apps.inventario.models import InventarioSede
from apps.negocios.models import Negocio
from apps.notificaciones.models import TipoNotificacion
from apps.pedidos.models import EstadoPedido, Pedido
from apps.sedes.models import Sede
from apps.usuarios.models import PerfilRepartidor, Rol, User

TARIFA_DOMICILIO = Decimal("3000")
PRECIO = Decimal("15000")


class FlujoBase(APITestCase):
    """Una sede abierta todo el día, con cobertura, un producto con stock y un usuario por rol."""

    def setUp(self):
        self.negocio = negocio_prueba()
        self.sede = Sede.objects.create(
            negocio=self.negocio, nombre="Sede Centro", direccion="Calle 1 # 2-3"
        )
        self.zona = habilitar_sede_para_pedidos(self.sede, tarifa=str(TARIFA_DOMICILIO))
        self.producto = producto_en_sede(self.sede, "Hamburguesa", str(PRECIO), stock=20)

        self.admin = crear_usuario_prueba("admin@flujos.test", Rol.ADMIN)
        self.operador = crear_usuario_prueba("operador@flujos.test", Rol.OPERADOR, sede=self.sede)
        self.cocina = crear_usuario_prueba("cocina@flujos.test", Rol.COCINA, sede=self.sede)
        self.repartidor = crear_usuario_prueba(
            "repartidor@flujos.test", Rol.REPARTIDOR, sede=self.sede, nombre="Carlos"
        )
        self.cliente = crear_usuario_prueba(
            "cliente@flujos.test", Rol.CLIENTE, nombre="Ana", telefono="3101112233"
        )

    # --- Utilidades: llaman a la API como lo haría el frontend ---------------

    def llamar(self, metodo, usuario, url, datos=None, **parametros):
        cabecera = auth_prueba(usuario) if usuario else {}
        accion = getattr(self.client, metodo)
        if metodo == "get":
            return accion(url, datos or {}, **cabecera, **parametros)
        # Los correos y alertas salen al confirmar la transacción (on_commit); en las
        # pruebas hay que pedir que se ejecuten, como ocurre en producción.
        with self.captureOnCommitCallbacks(execute=True):
            return accion(url, datos or {}, format="json", **cabecera, **parametros)

    def stock(self, producto=None):
        return InventarioSede.objects.get(sede=self.sede, producto=producto or self.producto).stock_actual

    def cuerpo_pedido(self, *, tipo="recoger", cantidad=1, **extra):
        datos = {
            "sede_id": str(self.sede.pk),
            "tipo": tipo,
            "metodo_pago": "efectivo",
            "detalles": [{"producto_id": str(self.producto.pk), "cantidad": cantidad}],
        }
        if tipo == "domicilio":
            datos.update(
                direccion_entrega="Calle 10 # 20-30",
                entrega_lat=LAT_PRUEBA,
                entrega_lng=LNG_PRUEBA,
            )
        datos.update(extra)
        return datos

    def crear_pedido(self, usuario=None, **kwargs):
        r = self.llamar("post", usuario or self.cliente, reverse("pedido_list_create"), self.cuerpo_pedido(**kwargs))
        self.assertEqual(r.status_code, status.HTTP_201_CREATED, r.data)
        return r.data

    def cambiar_estado(self, usuario, pedido_id, estado, esperado=status.HTTP_200_OK):
        r = self.llamar("patch", usuario, reverse("pedido_estado", args=[pedido_id]), {"estado": estado})
        self.assertEqual(r.status_code, esperado, r.data)
        return r

    def detalle(self, usuario, pedido_id):
        r = self.llamar("get", usuario, reverse("pedido_detalle", args=[pedido_id]))
        self.assertEqual(r.status_code, status.HTTP_200_OK, r.data)
        return r.data

    def asignar(self, usuario, pedido_id, repartidor):
        return self.llamar(
            "post", usuario, reverse("asignar_repartidor", args=[pedido_id]),
            {"repartidor_id": str(repartidor.pk)},
        )

    def tipos_de_notificacion(self, usuario):
        r = self.llamar("get", usuario, reverse("notificacion_list"))
        self.assertEqual(r.status_code, status.HTTP_200_OK, r.data)
        return [n["tipo"] for n in r.data["resultados"]]

    def disponible(self, repartidor):
        return PerfilRepartidor.objects.get(usuario=repartidor).disponible

    def entregar_domicilio(self, cliente=None):
        """Lleva un domicilio de Recibido a Entregado con el repartidor de la sede."""
        pedido = self.crear_pedido(cliente or self.cliente, tipo="domicilio")
        pid = pedido["id"]
        self.cambiar_estado(self.operador, pid, "en_preparacion")
        self.cambiar_estado(self.cocina, pid, "listo_despacho")
        self.assertEqual(self.asignar(self.operador, pid, self.repartidor).status_code, 200)
        self.cambiar_estado(self.repartidor, pid, "en_camino")
        self.cambiar_estado(self.repartidor, pid, "entregado")
        return pid


class FF01_AltaDeCuentas(FlujoBase):
    def test_ff01_cliente_se_registra_inicia_sesion_y_el_admin_activa_a_un_repartidor(self):
        """FF-01  Registro de cliente + alta de personal con enlace de activación (HU-1.x)."""
        # 1. Un cliente nuevo se registra e inicia sesión.
        r = self.client.post(
            reverse("registro_cliente"),
            {
                "email": "nuevo@flujos.test", "nombre": "Nuevo", "apellido": "Cliente",
                "telefono": "3200000000", "password": CLAVE_PRUEBA,
                "password_confirmacion": CLAVE_PRUEBA,
            },
            format="json",
        )
        self.assertEqual(r.status_code, status.HTTP_201_CREATED, r.data)
        login = self.client.post(
            reverse("login"), {"email": "nuevo@flujos.test", "password": CLAVE_PRUEBA}, format="json"
        )
        self.assertEqual(login.status_code, status.HTTP_200_OK, login.data)
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {login.data['access']}")
        yo = self.client.get(reverse("usuario_me"))
        self.assertEqual((yo.data["email"], yo.data["rol"]), ("nuevo@flujos.test", Rol.CLIENTE))
        self.client.credentials()

        # 2. El admin crea a un repartidor en la sede: queda sin contraseña y se envía un correo.
        mail.outbox.clear()
        r = self.llamar(
            "post", self.admin, reverse("registro_personal"),
            {
                "email": "nuevo.repartidor@flujos.test", "nombre": "Luis", "apellido": "Mora",
                "telefono": "3210000000", "rol": Rol.REPARTIDOR, "sedes_ids": [str(self.sede.pk)],
            },
        )
        self.assertEqual(r.status_code, status.HTTP_201_CREATED, r.data)
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].to, ["nuevo.repartidor@flujos.test"])
        sin_clave = self.client.post(
            reverse("login"), {"email": "nuevo.repartidor@flujos.test", "password": CLAVE_PRUEBA}, format="json"
        )
        self.assertGreaterEqual(sin_clave.status_code, 400)

        # 3. El empleado abre el enlace del correo, define su contraseña y entra.
        token = re.search(r"/activar-cuenta/([\w-]+)", mail.outbox[0].body).group(1)
        activar = self.client.post(
            reverse("activar_cuenta"),
            {"token": token, "password": CLAVE_PRUEBA, "password_confirmacion": CLAVE_PRUEBA},
            format="json",
        )
        self.assertEqual(activar.status_code, status.HTTP_200_OK, activar.data)
        login = self.client.post(
            reverse("login"), {"email": "nuevo.repartidor@flujos.test", "password": CLAVE_PRUEBA}, format="json"
        )
        self.assertEqual(login.status_code, status.HTTP_200_OK, login.data)

        # 4. El enlace es de un solo uso.
        reuso = self.client.post(
            reverse("activar_cuenta"),
            {"token": token, "password": CLAVE_PRUEBA, "password_confirmacion": CLAVE_PRUEBA},
            format="json",
        )
        self.assertEqual(reuso.status_code, status.HTTP_400_BAD_REQUEST)


class FF02_PedidoADomicilio(FlujoBase):
    def test_ff02_domicilio_completo_de_la_compra_a_la_entrega(self):
        """FF-02  Cotizar → pedir → preparar → asignar → entregar (HU-5, 6 y 7)."""
        # 1. El cliente cotiza: ve el costo de domicilio de la zona y puede confirmar.
        r = self.llamar("post", self.cliente, reverse("pedido_cotizar"), self.cuerpo_pedido(tipo="domicilio", cantidad=2))
        self.assertEqual(r.status_code, status.HTTP_200_OK, r.data)
        self.assertTrue(r.data["puede_confirmar"], r.data["problemas"])
        self.assertEqual(Decimal(r.data["costo_domicilio"]), TARIFA_DOMICILIO)
        self.assertEqual(Decimal(r.data["total"]), PRECIO * 2 + TARIFA_DOMICILIO)

        # 2. Lo confirma: queda Recibido, a su nombre, y descuenta del inventario.
        mail.outbox.clear()
        pedido = self.crear_pedido(tipo="domicilio", cantidad=2)
        pid = pedido["id"]
        self.assertEqual(pedido["estado"], "recibido")
        self.assertEqual(Decimal(pedido["total"]), PRECIO * 2 + TARIFA_DOMICILIO)
        self.assertEqual(self.stock(), 18)

        # 3. El operador lo ve en su panel y lo acepta; cocina lo prepara.
        listado = self.llamar("get", self.operador, reverse("pedido_list_create"), {"estado": "recibido"})
        self.assertIn(pid, [p["id"] for p in listado.data])
        self.cambiar_estado(self.operador, pid, "en_preparacion")
        self.cambiar_estado(self.cocina, pid, "listo_despacho")

        # 4. El operador asigna al repartidor, que queda ocupado cuando sale a entregar.
        self.assertEqual(self.asignar(self.operador, pid, self.repartidor).status_code, status.HTTP_200_OK)
        self.assertEqual(self.detalle(self.operador, pid)["repartidor_id"], str(self.repartidor.pk))
        self.cambiar_estado(self.repartidor, pid, "en_camino")
        self.assertFalse(self.disponible(self.repartidor))
        # El cliente recibe un correo con el cambio de estado.
        asuntos = [m.subject for m in mail.outbox if m.to == [self.cliente.email]]
        self.assertTrue(any(f"#{pid}" in a and "En camino" in a for a in asuntos), asuntos)

        # 5. Comparte su ubicación y entrega: queda libre y la ubicación se borra.
        r = self.llamar(
            "post", self.repartidor, reverse("pedido_ubicacion", args=[pid]),
            {"latitud": 3.451, "longitud": -76.531},
        )
        self.assertEqual(r.status_code, status.HTTP_204_NO_CONTENT, r.data)
        self.cambiar_estado(self.repartidor, pid, "entregado")
        self.assertTrue(self.disponible(self.repartidor))
        pedido = Pedido.objects.get(pk=pid)
        self.assertEqual(pedido.estado, EstadoPedido.ENTREGADO)
        self.assertIsNone(pedido.ubicacion_repartidor_lat)

        # 6. El historial conserva el recorrido completo y el cliente lo ve entregado.
        historial = self.detalle(self.operador, pid)["historial"]
        # La asignación del repartidor queda como una entrada más (sigue en «listo para despacho»).
        self.assertEqual(
            [h["estado"] for h in historial],
            ["recibido", "en_preparacion", "listo_despacho", "listo_despacho", "en_camino", "entregado"],
        )
        self.assertIn("Carlos", historial[3]["comentario"])
        propios = self.llamar("get", self.cliente, reverse("pedido_list_create"))
        self.assertEqual([(p["id"], p["estado"]) for p in propios.data], [(pid, "entregado")])

        # 7. Un pedido entregado ya no cambia de estado.
        self.cambiar_estado(self.operador, pid, "en_preparacion", status.HTTP_400_BAD_REQUEST)

    def test_ff02b_no_se_saltan_estados(self):
        """FF-02b  La cocina no puede entregar un pedido recién recibido."""
        pid = self.crear_pedido(tipo="domicilio")["id"]
        self.cambiar_estado(self.cocina, pid, "entregado", status.HTTP_400_BAD_REQUEST)
        self.assertEqual(Pedido.objects.get(pk=pid).estado, EstadoPedido.RECIBIDO)


class FF03_RecogerEnSede(FlujoBase):
    def test_ff03_recoger_en_sede_no_usa_repartidor(self):
        """FF-03  Pedido para recoger: Recibido → … → Listo → Entregado, sin repartidor."""
        pid = self.crear_pedido(tipo="recoger")["id"]
        self.cambiar_estado(self.operador, pid, "en_preparacion")
        self.cambiar_estado(self.cocina, pid, "listo_despacho")

        # Un recoger no se puede asignar ni lo ve el repartidor.
        self.assertEqual(self.asignar(self.operador, pid, self.repartidor).status_code, status.HTTP_400_BAD_REQUEST)
        visibles = self.llamar("get", self.repartidor, reverse("pedido_list_create"))
        self.assertNotIn(pid, [p["id"] for p in visibles.data])

        self.cambiar_estado(self.operador, pid, "entregado")
        pedido = Pedido.objects.get(pk=pid)
        self.assertEqual((pedido.estado, pedido.repartidor_id), (EstadoPedido.ENTREGADO, None))
        self.assertTrue(self.disponible(self.repartidor))


class FF04_Cancelaciones(FlujoBase):
    def test_ff04_el_cliente_cancela_en_recibido_y_se_repone_el_inventario(self):
        """FF-04  Cancelación del cliente (HU-5.6) y aviso al operador (HU-7.5)."""
        pid = self.crear_pedido(cantidad=3)["id"]
        self.assertEqual(self.stock(), 17)

        r = self.llamar("post", self.cliente, reverse("pedido_cancelar", args=[pid]), {"motivo": "Me equivoqué de sede"})

        self.assertEqual(r.status_code, status.HTTP_200_OK, r.data)
        self.assertEqual(r.data["estado"], "cancelado")
        self.assertEqual(self.stock(), 20)
        self.assertIn(TipoNotificacion.PEDIDO_CANCELADO, self.tipos_de_notificacion(self.operador))

    def test_ff04b_no_se_cancela_una_vez_en_preparacion(self):
        """FF-04b  Pasado Recibido, el cliente ya no puede cancelar."""
        pid = self.crear_pedido()["id"]
        self.cambiar_estado(self.operador, pid, "en_preparacion")

        r = self.llamar("post", self.cliente, reverse("pedido_cancelar", args=[pid]), {"motivo": "Tarde"})

        self.assertEqual(r.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(Pedido.objects.get(pk=pid).estado, EstadoPedido.EN_PREPARACION)
        self.assertEqual(self.stock(), 19)

    def test_ff05_el_operador_rechaza_con_motivo_y_el_cliente_lo_ve(self):
        """FF-05  Rechazo de la sede (HU-6.2): motivo mínimo de 10 caracteres."""
        pid = self.crear_pedido()["id"]
        url = reverse("pedido_rechazar", args=[pid])

        corto = self.llamar("post", self.operador, url, {"motivo": "No hay"})
        self.assertEqual(corto.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(Pedido.objects.get(pk=pid).estado, EstadoPedido.RECIBIDO)

        r = self.llamar("post", self.operador, url, {"motivo": "Se terminó el producto por hoy"})
        self.assertEqual(r.status_code, status.HTTP_200_OK, r.data)
        self.assertEqual(self.stock(), 20)
        visto_por_el_cliente = self.detalle(self.cliente, pid)
        self.assertEqual(visto_por_el_cliente["estado"], "cancelado")
        self.assertIn("Se terminó el producto", visto_por_el_cliente["motivo_cancelacion"])


class FF06_PedidoDeMostrador(FlujoBase):
    def test_ff06_el_operador_registra_un_cliente_y_le_crea_el_pedido(self):
        """FF-06  Alta rápida de cliente + pedido a su nombre (HU-5.8/5.9) y búsqueda del admin (HU-10.8)."""
        r = self.llamar(
            "post", self.operador, reverse("clientes_busqueda"),
            {"nombre": "Marta", "apellido": "Rojas", "telefono": "3159990000"},
        )
        self.assertEqual(r.status_code, status.HTTP_201_CREATED, r.data)
        cliente_id = r.data["id"]

        pedido = self.crear_pedido(self.operador, cliente_id=cliente_id, canal="mostrador")
        self.assertEqual(str(pedido["cliente_id"]), str(cliente_id))

        # El admin la encuentra por teléfono y ve su historial con el filtro por cliente.
        encontrados = self.llamar("get", self.admin, reverse("clientes_busqueda_admin"), {"q": "3159990000"})
        self.assertEqual([c["nombre"] for c in encontrados.data], ["Marta"])
        self.assertEqual(encontrados.data[0]["total_pedidos"], 1)
        historial = self.llamar("get", self.admin, reverse("pedido_list_create"), {"cliente": cliente_id})
        self.assertEqual([p["id"] for p in historial.data], [pedido["id"]])


class FF07_AsignacionAutomatica(FlujoBase):
    def test_ff07_con_asignacion_automatica_el_pedido_listo_sale_con_repartidor(self):
        """FF-07  Asignación automática del repartidor disponible (HU-6.6)."""
        r = self.llamar(
            "patch", self.operador, reverse("configuracion_reparto", args=[self.sede.pk]),
            {"asignacion_automatica_repartidor": True},
        )
        self.assertEqual(r.status_code, status.HTTP_200_OK, r.data)

        pid = self.crear_pedido(tipo="domicilio")["id"]
        self.cambiar_estado(self.operador, pid, "en_preparacion")
        self.cambiar_estado(self.cocina, pid, "listo_despacho")

        self.assertEqual(self.detalle(self.operador, pid)["repartidor_id"], str(self.repartidor.pk))
        self.assertIn(TipoNotificacion.REPARTIDOR_ASIGNADO, [n.tipo for n in self.repartidor.notificaciones.all()])

    def test_ff07b_sin_repartidor_disponible_se_avisa_y_se_asigna_al_liberarse(self):
        """FF-07b  Todos ocupados: alerta «sin repartidor» y asignación al quedar libre."""
        self.llamar(
            "patch", self.operador, reverse("configuracion_reparto", args=[self.sede.pk]),
            {"asignacion_automatica_repartidor": True},
        )
        primero = self.crear_pedido(tipo="domicilio")["id"]
        segundo = self.crear_pedido(tipo="domicilio")["id"]
        for pid in (primero, segundo):
            self.cambiar_estado(self.operador, pid, "en_preparacion")
            self.cambiar_estado(self.cocina, pid, "listo_despacho")
        # El único repartidor tomó el primero; el segundo queda esperando.
        self.cambiar_estado(self.repartidor, primero, "en_camino")
        self.assertIsNone(self.detalle(self.operador, segundo)["repartidor_id"])
        self.assertIn(TipoNotificacion.SIN_REPARTIDOR, self.tipos_de_notificacion(self.operador))

        self.cambiar_estado(self.repartidor, primero, "entregado")

        self.assertEqual(self.detalle(self.operador, segundo)["repartidor_id"], str(self.repartidor.pk))


class FF08_ReportesCoherentes(FlujoBase):
    def test_ff08_los_reportes_del_admin_cuadran_con_lo_que_paso(self):
        """FF-08  Dos entregas y una cancelación → reportes de ventas, entregas y repartidores (HU-10.x)."""
        entregado_1 = self.entregar_domicilio()
        entregado_2 = self.entregar_domicilio()
        cancelado = self.crear_pedido(tipo="recoger")["id"]
        self.llamar("post", self.cliente, reverse("pedido_cancelar", args=[cancelado]), {"motivo": "Ya no lo quiero"})

        hoy = timezone.localdate().isoformat()
        periodo = {"desde": hoy, "hasta": hoy}
        total_domicilio = PRECIO + TARIFA_DOMICILIO

        # Entregas y cancelaciones del día
        r = self.llamar("get", self.admin, reverse("reporte_entregas_cancelaciones_dia"))
        self.assertEqual(r.status_code, status.HTTP_200_OK, r.data)
        self.assertEqual((r.data["total_pedidos"], r.data["entregados"], r.data["cancelados"]), (3, 2, 1))
        self.assertEqual(r.data["porcentaje_cancelacion"], 33.3)
        self.assertIsNotNone(r.data["tiempo_promedio_entrega_min"])

        # Ventas por sede y zona: no incluyen el cancelado.
        r = self.llamar("get", self.admin, reverse("reporte_ventas_sede_zona"), periodo)
        self.assertEqual(r.status_code, status.HTTP_200_OK, r.data)
        self.assertEqual(r.data["total_pedidos"], 2)
        self.assertEqual(Decimal(str(r.data["total_vendido"])), total_domicilio * 2)

        # Desempeño de repartidores: las dos entregas son de Carlos.
        r = self.llamar("get", self.admin, reverse("reporte_desempeno_repartidores"), periodo)
        self.assertEqual(r.status_code, status.HTTP_200_OK, r.data)
        self.assertEqual(r.data["total_entregados"], 2)
        carlos = next(f for f in r.data["repartidores"] if f["repartidor_id"] == str(self.repartidor.pk))
        self.assertEqual(carlos["pedidos_entregados"], 2)
        self.assertIsNotNone(carlos["tiempo_promedio_entrega_min"])

        # Búsqueda de pedidos del admin: los tres, y solo el entregado con el filtro de estado.
        todos = self.llamar("get", self.admin, reverse("pedido_list_create"))
        self.assertEqual({p["id"] for p in todos.data}, {entregado_1, entregado_2, cancelado})
        solo_entregados = self.llamar("get", self.admin, reverse("pedido_list_create"), {"estado": "entregado"})
        self.assertEqual({p["id"] for p in solo_entregados.data}, {entregado_1, entregado_2})


class FF09_CoberturaYHorario(FlujoBase):
    def test_ff09_un_domicilio_fuera_de_cobertura_no_se_puede_confirmar(self):
        """FF-09  Dirección fuera de la zona: la cotización lo advierte y crear el pedido falla."""
        lejos = self.cuerpo_pedido(tipo="domicilio", entrega_lat="4.70", entrega_lng="-74.04")

        cotizacion = self.llamar("post", self.cliente, reverse("pedido_cotizar"), lejos)
        self.assertEqual(cotizacion.status_code, status.HTTP_200_OK, cotizacion.data)
        self.assertFalse(cotizacion.data["puede_confirmar"])

        r = self.llamar("post", self.cliente, reverse("pedido_list_create"), lejos)
        self.assertEqual(r.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(Pedido.objects.count(), 0)
        self.assertEqual(self.stock(), 20)

    def test_ff09b_el_stock_agotado_rechaza_el_pedido_sin_dejar_rastro(self):
        """FF-09b  Stock insuficiente: error claro y nada queda a medias."""
        InventarioSede.objects.filter(sede=self.sede, producto=self.producto).update(stock_actual=2)

        r = self.llamar("post", self.cliente, reverse("pedido_list_create"), self.cuerpo_pedido(cantidad=3))

        self.assertEqual(r.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("Stock insuficiente", str(r.data))
        self.assertEqual((Pedido.objects.count(), self.stock()), (0, 2))


class FF10_SeguridadEntreRoles(FlujoBase):
    def test_ff10_cada_rol_solo_hace_lo_suyo(self):
        """FF-10  Sin sesión 401; roles sin permiso 403; el cliente no opera pedidos."""
        pid = self.crear_pedido()["id"]
        hoy = {"desde": timezone.localdate().isoformat(), "hasta": timezone.localdate().isoformat()}

        self.assertEqual(self.client.get(reverse("pedido_list_create")).status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertEqual(
            self.llamar("patch", self.cliente, reverse("pedido_estado", args=[pid]), {"estado": "en_preparacion"}).status_code,
            status.HTTP_403_FORBIDDEN,
        )
        for usuario in (self.cliente, self.operador, self.cocina, self.repartidor):
            for nombre in ("reporte_desempeno_repartidores", "reporte_ventas_sede_zona"):
                self.assertEqual(
                    self.llamar("get", usuario, reverse(nombre), hoy).status_code,
                    status.HTTP_403_FORBIDDEN,
                    (usuario.rol, nombre),
                )
            self.assertEqual(
                self.llamar("get", usuario, reverse("clientes_busqueda_admin"), {"q": "a"}).status_code,
                status.HTTP_403_FORBIDDEN,
                usuario.rol,
            )
        self.assertEqual(
            self.llamar("post", self.operador, reverse("registro_personal"), {}).status_code,
            status.HTTP_403_FORBIDDEN,
        )

    def test_ff10b_un_cliente_no_ve_los_pedidos_de_otro(self):
        """FF-10b  Aislamiento entre clientes."""
        pid = self.crear_pedido()["id"]
        otro = crear_usuario_prueba("otro.cliente@flujos.test", Rol.CLIENTE)

        self.assertEqual(self.llamar("get", otro, reverse("pedido_list_create")).data, [])
        self.assertEqual(self.llamar("get", otro, reverse("pedido_detalle", args=[pid])).status_code, status.HTTP_404_NOT_FOUND)

    def test_ff10c_un_negocio_no_ve_ni_opera_los_datos_de_otro(self):
        """FF-10c  Aislamiento entre negocios y entre sedes."""
        pid = self.crear_pedido()["id"]
        otro_negocio = Negocio.objects.create(nombre="Otro negocio")
        sede_b = Sede.objects.create(negocio=otro_negocio, nombre="Sede B", direccion="Calle 9")
        admin_b = crear_usuario_prueba("admin.b@flujos.test", Rol.ADMIN, sede=sede_b)
        operador_b = crear_usuario_prueba("operador.b@flujos.test", Rol.OPERADOR, sede=sede_b)
        hoy = timezone.localdate().isoformat()

        # El admin del otro negocio no ve el pedido ni su reporte.
        self.assertEqual(self.llamar("get", admin_b, reverse("pedido_list_create")).data, [])
        reporte = self.llamar("get", admin_b, reverse("reporte_ventas_sede_zona"), {"desde": hoy, "hasta": hoy})
        self.assertEqual(reporte.data["total_pedidos"], 0)
        self.assertEqual(
            self.llamar("get", admin_b, reverse("clientes_busqueda_admin"), {"q": "ana"}).data, []
        )
        # Un operador de otra sede no puede mover el pedido.
        r = self.llamar("patch", operador_b, reverse("pedido_estado", args=[pid]), {"estado": "en_preparacion"})
        self.assertIn(r.status_code, (status.HTTP_403_FORBIDDEN, status.HTTP_404_NOT_FOUND))
        self.assertEqual(Pedido.objects.get(pk=pid).estado, EstadoPedido.RECIBIDO)
