import { useEffect, useMemo, useState } from "react"
import AdminLayout from "../../layouts/AdminLayout"
import Boton from "../../components/Boton"
import CampoSelect from "../../components/CampoSelect"
import CampoTexto from "../../components/CampoTexto"
import EtiquetaEstado from "../../components/EtiquetaEstado"
import MensajeAlerta from "../../components/MensajeAlerta"
import { listarPedidos, obtenerOpcionesBusqueda, obtenerPedido } from "../../api/pedidos"
import { mensajeDeError } from "../../utils/errores"
import { formatearFechaHora, moneda } from "../../utils/formato"
import { ESTADOS_PEDIDO, ETIQUETA_ESTADO, textoTipoPedido } from "../../utils/pedidos"

const TODOS = "todos"
const FILTROS_VACIOS = {
  q: "",
  fecha_desde: "",
  fecha_hasta: "",
  sede: TODOS,
  estado: TODOS,
  repartidor: TODOS,
  zona: TODOS,
}
const COLUMNAS =
  "grid grid-cols-[80px_130px_1fr_0.9fr_0.9fr_1fr_150px_110px] items-center gap-4"
const TITULOS = ["Pedido", "Fecha", "Cliente", "Sede", "Zona", "Repartidor", "Estado", "Total"]

// Convierte el formulario en query params: lo que está en "todos" o vacío no se envía.
function aParametros(filtros) {
  return Object.fromEntries(
    Object.entries(filtros).filter(([, valor]) => valor && valor !== TODOS && String(valor).trim()),
  )
}

function validar(filtros) {
  const numero = filtros.q.trim().replace(/^#/, "")
  if (numero && !/^\d+$/.test(numero)) return "El número de pedido solo lleva dígitos."
  if (filtros.fecha_desde && filtros.fecha_hasta && filtros.fecha_desde > filtros.fecha_hasta) {
    return "La fecha «Hasta» no puede ser anterior a «Desde»."
  }
  return ""
}

function etiquetaInactiva(texto, activa) {
  return activa === false ? `${texto} (inactiva)` : texto
}

function Dato({ etiqueta, children }) {
  return (
    <div className="flex flex-col gap-0.5">
      <span className="text-xs text-texto-sec">{etiqueta}</span>
      <span className="text-sm text-texto">{children || "—"}</span>
    </div>
  )
}

function ModalDetalle({ pedidoId, onCerrar }) {
  const [pedido, setPedido] = useState(null)
  const [error, setError] = useState("")

  useEffect(() => {
    let vigente = true
    obtenerPedido(pedidoId)
      .then((datos) => {
        if (vigente) setPedido(datos)
      })
      .catch((err) => {
        if (vigente) setError(mensajeDeError(err, "No se pudo cargar el pedido."))
      })
    return () => {
      vigente = false
    }
  }, [pedidoId])

  useEffect(() => {
    const alPresionar = (e) => e.key === "Escape" && onCerrar()
    window.addEventListener("keydown", alPresionar)
    return () => window.removeEventListener("keydown", alPresionar)
  }, [onCerrar])

  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center bg-black/50 p-4"
      onClick={onCerrar}
    >
      <div
        role="dialog"
        aria-modal="true"
        aria-labelledby="detalle-titulo"
        onClick={(e) => e.stopPropagation()}
        className="flex max-h-[90vh] w-full max-w-[720px] flex-col gap-5 overflow-y-auto rounded-2xl bg-white p-6 shadow-[0_8px_24px_rgba(0,0,0,0.2)]"
      >
        <div className="flex items-start justify-between gap-4">
          <h2 id="detalle-titulo" className="font-titulo text-2xl font-semibold text-texto">
            Pedido #{pedidoId}
          </h2>
          {pedido && <EtiquetaEstado estado={ETIQUETA_ESTADO[pedido.estado]} />}
        </div>

        {error && <MensajeAlerta tipo="error">{error}</MensajeAlerta>}
        {!pedido && !error && <p className="text-sm text-texto-sec">Cargando…</p>}

        {pedido && (
          <>
            {pedido.estado === "cancelado" && (
              <MensajeAlerta tipo="error">
                Motivo de cancelación: {pedido.motivo_cancelacion || "Sin motivo registrado."}
              </MensajeAlerta>
            )}

            <section className="grid grid-cols-2 gap-4 sm:grid-cols-3">
              <Dato etiqueta="Cliente">{pedido.cliente_nombre}</Dato>
              <Dato etiqueta="Teléfono">{pedido.cliente_telefono}</Dato>
              <Dato etiqueta="Creado">{formatearFechaHora(pedido.creado_en)}</Dato>
              <Dato etiqueta="Sede">{pedido.sede_nombre}</Dato>
              <Dato etiqueta="Tipo">{textoTipoPedido(pedido.tipo)}</Dato>
              <Dato etiqueta="Zona">{pedido.zona_nombre}</Dato>
              <Dato etiqueta="Repartidor">{pedido.repartidor_nombre}</Dato>
              <Dato etiqueta="Pago">{pedido.metodo_pago}</Dato>
              <Dato etiqueta="Canal">{pedido.canal}</Dato>
            </section>

            {pedido.tipo === "domicilio" && (
              <Dato etiqueta="Dirección de entrega">{pedido.direccion_entrega}</Dato>
            )}
            {pedido.observaciones && <Dato etiqueta="Observaciones">{pedido.observaciones}</Dato>}

            <section className="flex flex-col gap-2 border-t border-borde pt-4">
              <h3 className="font-semibold text-texto">Productos</h3>
              <ul className="flex flex-col gap-2 text-sm text-texto">
                {pedido.detalles.map((d) => (
                  <li key={d.id} className="flex justify-between gap-3">
                    <div className="min-w-0">
                      <p>
                        {d.cantidad} × {d.nombre_producto}
                      </p>
                      {d.opciones.length > 0 && (
                        <p className="text-xs text-texto-sec">
                          {d.opciones.map((o) => o.nombre_opcion).join(", ")}
                        </p>
                      )}
                      {d.notas_producto && (
                        <p className="text-xs text-texto-sec">Nota: {d.notas_producto}</p>
                      )}
                    </div>
                    <span className="shrink-0">{moneda(d.subtotal)}</span>
                  </li>
                ))}
              </ul>
              <div className="flex flex-col gap-1 border-t border-borde pt-2 text-sm text-texto-sec">
                <div className="flex justify-between">
                  <span>Subtotal</span>
                  <span>{moneda(pedido.subtotal)}</span>
                </div>
                {Number(pedido.descuento) > 0 && (
                  <div className="flex justify-between">
                    <span>Descuento{pedido.promocion_nombre ? ` (${pedido.promocion_nombre})` : ""}</span>
                    <span>−{moneda(pedido.descuento)}</span>
                  </div>
                )}
                {pedido.tipo === "domicilio" && (
                  <div className="flex justify-between">
                    <span>Domicilio</span>
                    <span>{moneda(pedido.costo_domicilio)}</span>
                  </div>
                )}
                <div className="flex justify-between font-semibold text-texto">
                  <span>Total</span>
                  <span>{moneda(pedido.total)}</span>
                </div>
              </div>
            </section>

            <section className="flex flex-col gap-2 border-t border-borde pt-4">
              <h3 className="font-semibold text-texto">Historial de estados</h3>
              <ol className="flex flex-col gap-3">
                {pedido.historial.map((h, i) => (
                  <li key={`${h.fecha_hora}-${i}`} className="flex gap-3 text-sm">
                    <span className="mt-1.5 h-2 w-2 shrink-0 rounded-full bg-acento" />
                    <div>
                      <p className="font-semibold text-texto">{h.estado_nombre}</p>
                      <p className="text-xs text-texto-sec">
                        {formatearFechaHora(h.fecha_hora)}
                        {h.cambiado_por_nombre && ` · ${h.cambiado_por_nombre}`}
                      </p>
                      {h.comentario && <p className="text-texto-sec">{h.comentario}</p>}
                    </div>
                  </li>
                ))}
              </ol>
            </section>
          </>
        )}

        <div className="flex justify-end">
          <Boton tipo="secundario" onClick={onCerrar}>
            Cerrar
          </Boton>
        </div>
      </div>
    </div>
  )
}

// Búsqueda de pedidos del negocio por número, fechas, sede, estado, repartidor y zona.
export default function BusquedaPedidos() {
  const [opciones, setOpciones] = useState({ sedes: [], zonas: [], repartidores: [] })
  const [filtros, setFiltros] = useState(FILTROS_VACIOS)
  const [aplicados, setAplicados] = useState(FILTROS_VACIOS)
  const [busqueda, setBusqueda] = useState(0)
  const [pedidos, setPedidos] = useState([])
  const [cargando, setCargando] = useState(true)
  const [error, setError] = useState("")
  const [errorOpciones, setErrorOpciones] = useState("")
  const [errorFiltros, setErrorFiltros] = useState("")
  const [detalleId, setDetalleId] = useState(null)

  useEffect(() => {
    let vigente = true
    obtenerOpcionesBusqueda()
      .then((datos) => {
        if (vigente) setOpciones(datos)
      })
      .catch((err) => {
        if (vigente) setErrorOpciones(mensajeDeError(err, "No se pudieron cargar los filtros."))
      })
    return () => {
      vigente = false
    }
  }, [])

  useEffect(() => {
    let vigente = true
    listarPedidos(aParametros(aplicados))
      .then((datos) => {
        if (!vigente) return
        setPedidos(datos)
        setError("")
      })
      .catch((err) => {
        if (!vigente) return
        setPedidos([])
        setError(mensajeDeError(err, "No se pudieron buscar los pedidos."))
      })
      .finally(() => {
        if (vigente) setCargando(false)
      })
    return () => {
      vigente = false
    }
  }, [aplicados, busqueda])

  // Las zonas se limitan a la sede elegida.
  const zonas = useMemo(
    () =>
      filtros.sede === TODOS
        ? opciones.zonas
        : opciones.zonas.filter((z) => z.sede_id === filtros.sede),
    [opciones.zonas, filtros.sede],
  )
  const nombreSede = useMemo(
    () => Object.fromEntries(opciones.sedes.map((s) => [s.id, s.nombre])),
    [opciones.sedes],
  )

  const cambiar = (campo) => (e) => {
    const valor = e.target.value
    setErrorFiltros("")
    setFiltros((actual) => {
      const siguiente = { ...actual, [campo]: valor }
      if (campo === "sede" && valor !== TODOS && actual.zona !== TODOS) {
        const zona = opciones.zonas.find((z) => z.id === actual.zona)
        if (zona?.sede_id !== valor) siguiente.zona = TODOS
      }
      return siguiente
    })
  }

  const buscar = (e) => {
    e.preventDefault()
    const problema = validar(filtros)
    setErrorFiltros(problema)
    if (problema) return
    setCargando(true)
    setAplicados({ ...filtros })
    setBusqueda((n) => n + 1)
  }

  const limpiar = () => {
    setErrorFiltros("")
    setFiltros(FILTROS_VACIOS)
    setCargando(true)
    setAplicados(FILTROS_VACIOS)
    setBusqueda((n) => n + 1)
  }

  const conTodos = (texto, lista) => [{ valor: TODOS, etiqueta: texto }, ...lista]

  return (
    <AdminLayout titulo="Buscar pedidos">
      {errorOpciones && <MensajeAlerta tipo="error">{errorOpciones}</MensajeAlerta>}

      <form
        onSubmit={buscar}
        className="flex flex-col gap-4 rounded-xl border border-borde bg-white p-4"
      >
        <div className="grid grid-cols-[repeat(auto-fill,minmax(190px,1fr))] gap-4">
          <CampoTexto
            etiqueta="N.° de pedido"
            placeholder="Ej. 1042"
            inputMode="numeric"
            value={filtros.q}
            onChange={cambiar("q")}
          />
          <CampoTexto
            etiqueta="Desde"
            type="date"
            value={filtros.fecha_desde}
            max={filtros.fecha_hasta || undefined}
            onChange={cambiar("fecha_desde")}
          />
          <CampoTexto
            etiqueta="Hasta"
            type="date"
            value={filtros.fecha_hasta}
            min={filtros.fecha_desde || undefined}
            onChange={cambiar("fecha_hasta")}
          />
          <CampoSelect
            etiqueta="Sede"
            required={false}
            opciones={conTodos(
              "Todas las sedes",
              opciones.sedes.map((s) => ({ valor: s.id, etiqueta: etiquetaInactiva(s.nombre, s.activa) })),
            )}
            value={filtros.sede}
            onChange={cambiar("sede")}
          />
          <CampoSelect
            etiqueta="Estado"
            required={false}
            opciones={conTodos("Todos los estados", ESTADOS_PEDIDO)}
            value={filtros.estado}
            onChange={cambiar("estado")}
          />
          <CampoSelect
            etiqueta="Repartidor"
            required={false}
            opciones={conTodos(
              "Todos los repartidores",
              opciones.repartidores.map((r) => ({
                valor: r.id,
                etiqueta: r.activo ? r.nombre : `${r.nombre} (inactivo)`,
              })),
            )}
            value={filtros.repartidor}
            onChange={cambiar("repartidor")}
          />
          <CampoSelect
            etiqueta="Zona de cobertura"
            required={false}
            opciones={conTodos(
              "Todas las zonas",
              zonas.map((z) => ({
                valor: z.id,
                etiqueta:
                  filtros.sede === TODOS
                    ? `${etiquetaInactiva(z.nombre, z.activa)} · ${nombreSede[z.sede_id] ?? ""}`
                    : etiquetaInactiva(z.nombre, z.activa),
              })),
            )}
            value={filtros.zona}
            onChange={cambiar("zona")}
          />
        </div>
        {errorFiltros && <MensajeAlerta tipo="error">{errorFiltros}</MensajeAlerta>}
        <div className="flex flex-wrap justify-end gap-3">
          <Boton type="button" tipo="secundario" onClick={limpiar}>
            Limpiar filtros
          </Boton>
          <Boton type="submit" disabled={cargando}>
            {cargando ? "Buscando…" : "Buscar"}
          </Boton>
        </div>
      </form>

      {error && <MensajeAlerta tipo="error">{error}</MensajeAlerta>}

      <div className="overflow-x-auto rounded-xl border border-borde bg-white p-4">
        <div className="min-w-[1000px]">
          <div className={`${COLUMNAS} py-3 text-xs leading-4 text-texto-sec`}>
            {TITULOS.map((titulo) => (
              <p key={titulo}>{titulo}</p>
            ))}
          </div>

          {cargando && <p className="py-6 text-sm text-texto-sec">Buscando pedidos…</p>}
          {!cargando && !error && pedidos.length === 0 && (
            <p className="py-6 text-sm text-texto-sec">No hay pedidos con estos filtros.</p>
          )}
          {!cargando && pedidos.length > 0 && (
            <p className="pb-2 text-xs text-texto-sec">
              {pedidos.length} {pedidos.length === 1 ? "pedido" : "pedidos"} · haz clic en uno para
              ver su detalle
            </p>
          )}

          {!cargando &&
            pedidos.map((pedido) => (
              <button
                key={pedido.id}
                type="button"
                onClick={() => setDetalleId(pedido.id)}
                className={`${COLUMNAS} w-full border-t border-borde py-3 text-left text-sm leading-5 text-texto hover:bg-fondo`}
              >
                <span className="font-semibold">#{pedido.id}</span>
                <span>{formatearFechaHora(pedido.creado_en)}</span>
                <span className="min-w-0">
                  <span className="block truncate">{pedido.cliente_nombre}</span>
                  <span className="block text-xs text-texto-sec">{pedido.cliente_telefono}</span>
                </span>
                <span className="min-w-0 truncate">{pedido.sede_nombre}</span>
                <span className="min-w-0 truncate">{pedido.zona_nombre ?? "—"}</span>
                <span className="min-w-0 truncate">{pedido.repartidor_nombre ?? "—"}</span>
                <span>
                  <EtiquetaEstado estado={ETIQUETA_ESTADO[pedido.estado]} />
                </span>
                <span>{moneda(pedido.total)}</span>
              </button>
            ))}
        </div>
      </div>

      {detalleId !== null && (
        <ModalDetalle pedidoId={detalleId} onCerrar={() => setDetalleId(null)} />
      )}
    </AdminLayout>
  )
}
