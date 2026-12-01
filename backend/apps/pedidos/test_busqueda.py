"""Búsqueda de pedidos del administrador por fecha, sede, estado, repartidor y zona."""

from datetime import datetime
from decimal import Decimal

from django.db import connection
from django.test.utils import CaptureQueriesContext
from django.urls import reverse
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APITestCase

from apps.cobertura.models import TipoCobertura, ZonaCobertura
from apps.core.datos_prueba import (
    LAT_PRUEBA,
    LNG_PRUEBA,
    auth_prueba,
    crear_usuario_prueba,
    habilitar_sede_para_pedidos,
    negocio_prueba,
    producto_en_sede,
)
from apps.negocios.models import Negocio
from apps.sedes.models import Sede
from apps.usuarios.models import Rol

from .models import Pedido
from .services import cancelar_pedido, crear_pedido


def _dia(anio, mes, dia, hora=12):
    return timezone.make_aware(datetime(anio, mes, dia, hora, 0))


class BusquedaPedidosAdminTests(APITestCase):
    def setUp(self):
        self.url = reverse("pedido_list_create")

        # Negocio A: dos sedes, cada una con su zona; dos repartidores.
        self.negocio = negocio_prueba()
        self.centro = Sede.objects.create(negocio=self.negocio, nombre="Centro", direccion="C1")
        self.norte = Sede.objects.create(negocio=self.negocio, nombre="Norte", direccion="N1")
        self.zona_centro = habilitar_sede_para_pedidos(self.centro)
        self.zona_norte = habilitar_sede_para_pedidos(self.norte)
        self.zona_centro_2 = ZonaCobertura.objects.create(
            sede=self.centro,
            nombre="Centro sur",
            tipo=TipoCobertura.RADIO,
            centro_lat=Decimal(LAT_PRUEBA),
            centro_lng=Decimal(LNG_PRUEBA),
            radio_km=Decimal("1"),
            tiempo_estimado_min=20,
        )
        self.admin = crear_usuario_prueba("admin.busq@example.com", Rol.ADMIN)
        self.rep_ana = crear_usuario_prueba(
            "ana.busq@example.com", Rol.REPARTIDOR, sede=self.centro, nombre="Ana"
        )
        self.rep_beto = crear_usuario_prueba(
            "beto.busq@example.com", Rol.REPARTIDOR, sede=self.norte, nombre="Beto"
        )
        self.cliente = crear_usuario_prueba("cli.busq@example.com", Rol.CLIENTE)
        self.prod_centro = producto_en_sede(self.centro)
        self.prod_norte = producto_en_sede(self.norte, nombre="Perro")

        # Negocio B: aislado del A.
        self.negocio_b = Negocio.objects.create(nombre="Negocio B")
        self.sede_b = Sede.objects.create(negocio=self.negocio_b, nombre="Sede B", direccion="B1")
        self.zona_b = habilitar_sede_para_pedidos(self.sede_b)
        self.admin_b = crear_usuario_prueba("admin.b@example.com", Rol.ADMIN, sede=self.sede_b)
        self.rep_b = crear_usuario_prueba("rep.b@example.com", Rol.REPARTIDOR, sede=self.sede_b)
        self.prod_b = producto_en_sede(self.sede_b, nombre="Arepa")

        # Pedidos de A con fecha, estado, repartidor y zona controlados.
        self.p1 = self._pedido(self.centro, _dia(2026, 11, 10), "entregado", self.rep_ana, self.zona_centro)
        self.p2 = self._pedido(self.centro, _dia(2026, 11, 12), "en_camino", self.rep_ana, self.zona_centro_2)
        self.p3 = self._pedido(self.norte, _dia(2026, 11, 12), "entregado", self.rep_beto, self.zona_norte)
        self.p4 = self._pedido(self.centro, _dia(2026, 11, 15), "recibido", None, self.zona_centro)
        self.p5 = self._pedido(self.centro, _dia(2026, 11, 12), "entregado", self.rep_ana, self.zona_centro)
        # Pedido de B el mismo día y estado que varios de A.
        self.pb = self._pedido(self.sede_b, _dia(2026, 11, 12), "entregado", self.rep_b, self.zona_b)

    def _pedido(self, sede, creado_en, estado, repartidor, zona):
        producto = {self.centro: self.prod_centro, self.norte: self.prod_norte}.get(sede, self.prod_b)
        pedido = crear_pedido(
            sede=sede,
            cliente=self.cliente,
            tipo="domicilio",
            direccion_entrega="Calle 5",
            entrega_lat=Decimal(LAT_PRUEBA),
            entrega_lng=Decimal(LNG_PRUEBA),
            detalles=[{"producto": producto, "cantidad": 1}],
        )
        Pedido.objects.filter(pk=pedido.pk).update(
            creado_en=creado_en, estado=estado, repartidor=repartidor, zona=zona
        )
        return pedido

    def _buscar(self, usuario=None, **params):
        return self.client.get(self.url, params, **auth_prueba(usuario or self.admin))

    def _ids(self, respuesta):
        self.assertEqual(respuesta.status_code, status.HTTP_200_OK, respuesta.data)
        return sorted(p["id"] for p in respuesta.data)

    # --- Filtros individuales ---------------------------------------------

    def test_sin_filtros_ve_todos_los_de_su_negocio(self):
        self.assertEqual(
            self._ids(self._buscar()),
            sorted([self.p1.pk, self.p2.pk, self.p3.pk, self.p4.pk, self.p5.pk]),
        )

    def test_por_rango_de_fechas(self):
        self.assertEqual(
            self._ids(self._buscar(fecha_desde="2026-11-11", fecha_hasta="2026-11-12")),
            sorted([self.p2.pk, self.p3.pk, self.p5.pk]),
        )
        self.assertEqual(self._ids(self._buscar(fecha_desde="2026-11-13")), [self.p4.pk])
        self.assertEqual(self._ids(self._buscar(fecha_hasta="2026-11-10")), [self.p1.pk])

    def test_el_rango_incluye_ambos_extremos(self):
        self.assertEqual(
            self._ids(self._buscar(fecha_desde="2026-11-10", fecha_hasta="2026-11-10")),
            [self.p1.pk],
        )

    def test_las_fechas_usan_el_dia_local(self):
        # 23:30 en Bogotá ya es el día siguiente en UTC: debe contar como el 20.
        tarde = self._pedido(self.centro, _dia(2026, 11, 20, hora=23), "recibido", None, self.zona_centro)
        Pedido.objects.filter(pk=tarde.pk).update(
            creado_en=timezone.make_aware(datetime(2026, 11, 20, 23, 30))
        )
        self.assertEqual(self._ids(self._buscar(fecha_desde="2026-11-20", fecha_hasta="2026-11-20")), [tarde.pk])

    def test_fecha_exacta_sigue_funcionando(self):
        self.assertEqual(
            self._ids(self._buscar(fecha="2026-11-12")),
            sorted([self.p2.pk, self.p3.pk, self.p5.pk]),
        )

    def test_desde_posterior_a_hasta_es_error(self):
        respuesta = self._buscar(fecha_desde="2026-11-15", fecha_hasta="2026-11-10")
        self.assertEqual(respuesta.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("fecha_hasta", respuesta.data)

    def test_por_sede(self):
        self.assertEqual(self._ids(self._buscar(sede=str(self.norte.pk))), [self.p3.pk])

    def test_por_estado_uno_o_varios_sin_importar_mayusculas(self):
        self.assertEqual(self._ids(self._buscar(estado="recibido")), [self.p4.pk])
        self.assertEqual(self._ids(self._buscar(estado="EN_CAMINO")), [self.p2.pk])
        self.assertEqual(
            self._ids(self._buscar(estado="RECIBIDO,en_camino")), sorted([self.p2.pk, self.p4.pk])
        )

    def test_estado_invalido_es_error(self):
        self.assertEqual(self._buscar(estado="perdido").status_code, status.HTTP_400_BAD_REQUEST)

    def test_por_repartidor(self):
        self.assertEqual(
            self._ids(self._buscar(repartidor=str(self.rep_ana.pk))),
            sorted([self.p1.pk, self.p2.pk, self.p5.pk]),
        )
        self.assertEqual(self._ids(self._buscar(repartidor=str(self.rep_beto.pk))), [self.p3.pk])

    def test_por_zona(self):
        self.assertEqual(
            self._ids(self._buscar(zona=str(self.zona_centro.pk))),
            sorted([self.p1.pk, self.p4.pk, self.p5.pk]),
        )
        self.assertEqual(self._ids(self._buscar(zona=str(self.zona_centro_2.pk))), [self.p2.pk])

    # --- Búsqueda por número ------------------------------------------------

    def test_por_numero_de_pedido(self):
        self.assertEqual(self._ids(self._buscar(q=str(self.p3.pk))), [self.p3.pk])
        self.assertEqual(self._ids(self._buscar(q=f"#{self.p3.pk}")), [self.p3.pk])
        self.assertEqual(self._ids(self._buscar(q=f"  {self.p3.pk} ")), [self.p3.pk])

    def test_numero_inexistente_no_trae_nada(self):
        self.assertEqual(self._ids(self._buscar(q="999999")), [])

    def test_numero_no_numerico_es_error(self):
        respuesta = self._buscar(q="abc")
        self.assertEqual(respuesta.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("q", respuesta.data)

    def test_numero_combinado_con_filtros_que_no_cumple(self):
        self.assertEqual(self._ids(self._buscar(q=str(self.p3.pk), sede=str(self.centro.pk))), [])

    # --- Filtros combinados -------------------------------------------------

    def test_combinados_fecha_sede_estado_repartidor_y_zona(self):
        respuesta = self._buscar(
            fecha_desde="2026-11-11",
            fecha_hasta="2026-11-13",
            sede=str(self.centro.pk),
            estado="entregado",
            repartidor=str(self.rep_ana.pk),
            zona=str(self.zona_centro.pk),
        )
        self.assertEqual(self._ids(respuesta), [self.p5.pk])

    def test_combinados_sin_resultados(self):
        respuesta = self._buscar(sede=str(self.norte.pk), repartidor=str(self.rep_ana.pk))
        self.assertEqual(self._ids(respuesta), [])

    def test_parametros_vacios_se_ignoran(self):
        respuesta = self._buscar(
            q="", fecha_desde="", fecha_hasta="", sede="", estado="", repartidor="", zona=" "
        )
        self.assertEqual(len(self._ids(respuesta)), 5)

    def test_vacios_mezclados_con_filtros_llenos(self):
        respuesta = self._buscar(sede=str(self.norte.pk), estado="", zona="", repartidor="")
        self.assertEqual(self._ids(respuesta), [self.p3.pk])

    def test_identificadores_mal_formados_son_error(self):
        for campo in ("sede", "zona", "repartidor"):
            with self.subTest(campo=campo):
                respuesta = self._buscar(**{campo: "no-es-uuid"})
                self.assertEqual(respuesta.status_code, status.HTTP_400_BAD_REQUEST)

    # --- Aislamiento entre negocios -------------------------------------------

    def test_admin_de_otro_negocio_solo_ve_los_suyos(self):
        self.assertEqual(self._ids(self._buscar(self.admin_b)), [self.pb.pk])
        self.assertEqual(self._ids(self._buscar(self.admin_b, fecha="2026-11-12")), [self.pb.pk])

    def test_no_encuentra_por_numero_un_pedido_ajeno(self):
        self.assertEqual(self._ids(self._buscar(self.admin_b, q=str(self.p1.pk))), [])
        self.assertEqual(self._ids(self._buscar(q=str(self.pb.pk))), [])

    def test_sede_de_otro_negocio_es_prohibida(self):
        respuesta = self._buscar(sede=str(self.sede_b.pk))
        self.assertEqual(respuesta.status_code, status.HTTP_403_FORBIDDEN)

    def test_zona_de_otro_negocio_es_error(self):
        respuesta = self._buscar(zona=str(self.zona_b.pk))
        self.assertEqual(respuesta.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("zona", respuesta.data)

    def test_repartidor_de_otro_negocio_es_error(self):
        respuesta = self._buscar(repartidor=str(self.rep_b.pk))
        self.assertEqual(respuesta.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("repartidor", respuesta.data)

    # --- Datos legibles y rendimiento ---------------------------------------

    def test_la_respuesta_trae_datos_legibles(self):
        pedido = next(p for p in self._buscar(q=str(self.p2.pk)).data)
        self.assertEqual(pedido["sede_nombre"], "Centro")
        self.assertEqual(pedido["zona_id"], str(self.zona_centro_2.pk))
        self.assertEqual(pedido["zona_nombre"], "Centro sur")
        self.assertEqual(pedido["repartidor_nombre"], "Ana Prueba")
        self.assertEqual(pedido["cliente_nombre"], self.cliente.nombre_completo)
        self.assertEqual(pedido["detalles"][0]["nombre_producto"], "Hamburguesa")

    def test_las_consultas_no_crecen_con_el_numero_de_pedidos(self):
        with CaptureQueriesContext(connection) as antes:
            self._buscar()
        for _ in range(4):
            self._pedido(self.norte, _dia(2026, 11, 12), "entregado", self.rep_beto, self.zona_norte)
        with CaptureQueriesContext(connection) as despues:
            respuesta = self._buscar()
        self.assertEqual(len(respuesta.data), 9)
        self.assertEqual(len(despues), len(antes))


class DetallePedidoAdminTests(APITestCase):
    def setUp(self):
        self.sede = Sede.objects.create(negocio=negocio_prueba(), nombre="Centro", direccion="C1")
        habilitar_sede_para_pedidos(self.sede)
        self.admin = crear_usuario_prueba("admin.det@example.com", Rol.ADMIN)
        self.cliente = crear_usuario_prueba("cli.det@example.com", Rol.CLIENTE)
        self.otro_cliente = crear_usuario_prueba("otro.det@example.com", Rol.CLIENTE)
        negocio_b = Negocio.objects.create(nombre="Negocio B")
        self.sede_b = Sede.objects.create(negocio=negocio_b, nombre="Sede B", direccion="B1")
        self.admin_b = crear_usuario_prueba("admin.detb@example.com", Rol.ADMIN, sede=self.sede_b)
        self.pedido = crear_pedido(
            sede=self.sede,
            cliente=self.cliente,
            tipo="domicilio",
            direccion_entrega="Calle 5 # 10-20",
            entrega_lat=Decimal(LAT_PRUEBA),
            entrega_lng=Decimal(LNG_PRUEBA),
            detalles=[{"producto": producto_en_sede(self.sede), "cantidad": 2}],
        )

    def _detalle(self, usuario):
        return self.client.get(
            reverse("pedido_detalle", args=[self.pedido.pk]), **auth_prueba(usuario)
        )

    def test_incluye_productos_direccion_historial_y_motivo(self):
        cancelar_pedido(self.pedido.pk, usuario=self.cliente, motivo="Ya no lo necesito")

        respuesta = self._detalle(self.admin)

        self.assertEqual(respuesta.status_code, status.HTTP_200_OK)
        datos = respuesta.data
        self.assertEqual(datos["direccion_entrega"], "Calle 5 # 10-20")
        self.assertEqual(datos["detalles"][0]["cantidad"], 2)
        self.assertEqual(datos["motivo_cancelacion"], "Ya no lo necesito")
        self.assertEqual([h["estado"] for h in datos["historial"]], ["recibido", "cancelado"])
        self.assertEqual(datos["historial"][1]["estado_nombre"], "Cancelado")
        self.assertEqual(datos["historial"][1]["cambiado_por_nombre"], self.cliente.nombre_completo)

    def test_admin_de_otro_negocio_no_lo_ve(self):
        self.assertEqual(self._detalle(self.admin_b).status_code, status.HTTP_404_NOT_FOUND)

    def test_el_cliente_ve_solo_el_suyo(self):
        self.assertEqual(self._detalle(self.cliente).status_code, status.HTTP_200_OK)
        self.assertEqual(self._detalle(self.otro_cliente).status_code, status.HTTP_404_NOT_FOUND)


class OpcionesBusquedaTests(APITestCase):
    def setUp(self):
        self.url = reverse("pedido_filtros")
        self.centro = Sede.objects.create(negocio=negocio_prueba(), nombre="Centro", direccion="C1")
        self.zona = habilitar_sede_para_pedidos(self.centro)
        self.admin = crear_usuario_prueba("admin.op@example.com", Rol.ADMIN)
        self.rep = crear_usuario_prueba("rep.op@example.com", Rol.REPARTIDOR, sede=self.centro, nombre="Ana")
        self.cocina = crear_usuario_prueba("coc.op@example.com", Rol.COCINA, sede=self.centro)
        self.cliente = crear_usuario_prueba("cli.op@example.com", Rol.CLIENTE)
        negocio_b = Negocio.objects.create(nombre="Negocio B")
        self.sede_b = Sede.objects.create(negocio=negocio_b, nombre="Sede B", direccion="B1")
        habilitar_sede_para_pedidos(self.sede_b)
        crear_usuario_prueba("rep.opb@example.com", Rol.REPARTIDOR, sede=self.sede_b)

    def test_solo_sedes_zonas_y_repartidores_del_negocio(self):
        respuesta = self.client.get(self.url, **auth_prueba(self.admin))

        self.assertEqual(respuesta.status_code, status.HTTP_200_OK)
        self.assertEqual([s["nombre"] for s in respuesta.data["sedes"]], ["Centro"])
        self.assertEqual(
            [(z["id"], z["sede_id"]) for z in respuesta.data["zonas"]],
            [(str(self.zona.pk), str(self.centro.pk))],
        )
        self.assertEqual([r["id"] for r in respuesta.data["repartidores"]], [str(self.rep.pk)])

    def test_incluye_zonas_y_repartidores_inactivos(self):
        ZonaCobertura.objects.filter(pk=self.zona.pk).update(activa=False)
        self.rep.is_active = False
        self.rep.save(update_fields=["is_active"])

        datos = self.client.get(self.url, **auth_prueba(self.admin)).data

        self.assertFalse(datos["zonas"][0]["activa"])
        self.assertFalse(datos["repartidores"][0]["activo"])

    def test_el_cliente_no_accede(self):
        self.assertEqual(
            self.client.get(self.url, **auth_prueba(self.cliente)).status_code,
            status.HTTP_403_FORBIDDEN,
        )
        self.assertEqual(self.client.get(self.url).status_code, status.HTTP_401_UNAUTHORIZED)
