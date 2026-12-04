import { useEffect, useState } from "react"
import { useNavigate } from "react-router-dom"
import AdminLayout from "../../layouts/AdminLayout"
import Boton from "../../components/Boton"
import MensajeAlerta from "../../components/MensajeAlerta"
import { obtenerEntregasCancelacionesDia, obtenerVentasSedeZona } from "../../api/reportes"
import { usePedidos } from "../../hooks/usePedidos"
import { mensajeDeError } from "../../utils/errores"
import { moneda } from "../../utils/formato"
import { ESTADOS_PEDIDO } from "../../utils/pedidos"

const INTERVALO_MS = 30000

// Fecha local en formato AAAA-MM-DD.
function aTexto(fecha) {
  const mes = String(fecha.getMonth() + 1).padStart(2, "0")
  const dia = String(fecha.getDate()).padStart(2, "0")
  return `${fecha.getFullYear()}-${mes}-${dia}`
}

function Dato({ titulo, valor, nota }) {
  return (
    <div className="flex min-w-[220px] flex-1 flex-col gap-1 rounded-xl border border-borde bg-white p-5">
      <span className="text-sm text-texto-sec">{titulo}</span>
      <span className="font-titulo text-3xl font-semibold text-texto">{valor}</span>
      {nota && <span className="text-xs text-texto-sec">{nota}</span>}
    </div>
  )
}

// Panel con los pedidos y las ventas del día del negocio (HU-10.1).
export default function PedidosVentasDia() {
  const navigate = useNavigate()
  const hoy = aTexto(new Date())
  const [sede, setSede] = useState("")
  const [ventas, setVentas] = useState(null)
  const [errorVentas, setErrorVentas] = useState("")
  const [servicio, setServicio] = useState(null)
  const [errorServicio, setErrorServicio] = useState("")
  const { pedidos, cargando, error } = usePedidos({ fecha: hoy, sede })

  useEffect(() => {
    let vigente = true
    const cargar = () =>
      obtenerVentasSedeZona(hoy, hoy)
        .then((datos) => {
          if (!vigente) return
          setVentas(datos)
          setErrorVentas("")
        })
        .catch((err) => {
          if (vigente) setErrorVentas(mensajeDeError(err, "No se pudieron cargar las ventas del día."))
        })

    cargar()
    const temporizador = setInterval(cargar, INTERVALO_MS)
    return () => {
      vigente = false
      clearInterval(temporizador)
    }
  }, [hoy])

    // Tiempo promedio de entrega y cancelaciones (HU-10.2); se vuelve a pedir al cambiar de sede.
  useEffect(() => {
    let vigente = true
    const cargar = () =>
      obtenerEntregasCancelacionesDia(sede)
        .then((datos) => {
          if (!vigente) return
          setServicio(datos)
          setErrorServicio("")
        })
        .catch((err) => {
          if (vigente) {
            setErrorServicio(
              mensajeDeError(err, "No se pudo cargar el tiempo de entrega y las cancelaciones."),
            )
          }
        })

    cargar()
    const temporizador = setInterval(cargar, INTERVALO_MS)
    return () => {
      vigente = false
      clearInterval(temporizador)
    }
  }, [sede])

  const sedes = ventas?.sedes ?? []
  const filaSede = sede ? sedes.find((s) => s.sede_id === sede) : null
  const totalVendido = Number(filaSede ? filaSede.valor_vendido : (ventas?.total_vendido ?? 0))
  const cancelados = pedidos.filter((p) => p.estado === "cancelado").length
  const contar = (valor) => pedidos.filter((p) => p.estado === valor).length

  return (
    <AdminLayout titulo="Pedidos y ventas del día">
      <div className="flex flex-wrap items-end justify-between gap-4">
        <label className="flex flex-col gap-1 text-sm text-texto">
          Sede
          <select
            value={sede}
            onChange={(e) => setSede(e.target.value)}
            className="rounded-lg border border-borde bg-white px-3 py-2 text-sm text-texto"
          >
            <option value="">Todas las sedes</option>
            {sedes.map((s) => (
              <option key={s.sede_id} value={s.sede_id}>
                {s.sede_nombre}
              </option>
            ))}
          </select>
        </label>
        <Boton tipo="secundario" onClick={() => navigate("/operador/pedidos")}>
          Ver pedidos de hoy
        </Boton>
      </div>

      {errorVentas && <MensajeAlerta tipo="error">{errorVentas}</MensajeAlerta>}
      {errorServicio && <MensajeAlerta tipo="error">{errorServicio}</MensajeAlerta>}
      {error && <MensajeAlerta tipo="error">{error}</MensajeAlerta>}

      <div className="flex flex-wrap gap-4">
        <Dato
          titulo="Pedidos del día"
          valor={cargando ? "…" : pedidos.length}
          nota={!cargando && cancelados > 0 ? `${cancelados} cancelados incluidos` : undefined}
        />
        <Dato
          titulo="Ventas del día"
          valor={moneda(totalVendido)}
          nota="No incluye pedidos cancelados"
        />
      </div>

      <section className="flex flex-col gap-3">
        <h2 className="font-titulo text-xl font-semibold text-texto">Calidad del servicio</h2>
        <div className="flex flex-wrap gap-4">
          <Dato
            titulo="Tiempo promedio de entrega"
            valor={
              !servicio
                ? "…"
                : servicio.tiempo_promedio_entrega_min === null
                  ? "—"
                  : `${servicio.tiempo_promedio_entrega_min} min`
            }
            nota={
              servicio
                ? servicio.entregados === 0
                  ? "Aún no hay pedidos entregados hoy"
                  : `Sobre ${servicio.entregados} pedidos entregados hoy`
                : undefined
            }
          />
          <Dato
            titulo="Cancelaciones del día"
            valor={servicio ? servicio.cancelados : "…"}
            nota={
              servicio && servicio.porcentaje_cancelacion !== null
                ? `${servicio.porcentaje_cancelacion}% de los pedidos del día`
                : undefined
            }
          />
        </div>
      </section>

      <section className="flex flex-col gap-3">
        <h2 className="font-titulo text-xl font-semibold text-texto">Pedidos por estado</h2>
        <div className="flex flex-wrap gap-4">
          {ESTADOS_PEDIDO.map((estado) => (
            <Dato
              key={estado.valor}
              titulo={estado.etiqueta}
              valor={cargando ? "…" : contar(estado.valor)}
            />
          ))}
        </div>
      </section>

      <p className="text-sm text-texto-sec">Se actualiza cada 30 segundos.</p>
    </AdminLayout>
  )
}