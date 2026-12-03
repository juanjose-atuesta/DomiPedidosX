import { useState } from "react"
import AdminLayout from "../../layouts/AdminLayout"
import Boton from "../../components/Boton"
import CampoTexto from "../../components/CampoTexto"
import MensajeAlerta from "../../components/MensajeAlerta"
import { obtenerDesempenoRepartidores } from "../../api/reportes"
import { mensajeDeError } from "../../utils/errores"

// Fecha local en formato AAAA-MM-DD (toISOString la correría un día por la zona horaria).
function aTexto(fecha) {
  const mes = String(fecha.getMonth() + 1).padStart(2, "0")
  const dia = String(fecha.getDate()).padStart(2, "0")
  return `${fecha.getFullYear()}-${mes}-${dia}`
}

function minutos(valor) {
  return valor === null || valor === undefined ? "—" : `${valor.toLocaleString("es-CO")} min`
}

// Pedidos entregados y tiempo promedio de entrega de cada repartidor en un período (HU-10.6).
export default function ReporteDesempenoRepartidores() {
  const hoy = new Date()
  const [desde, setDesde] = useState(aTexto(new Date(hoy.getFullYear(), hoy.getMonth(), 1)))
  const [hasta, setHasta] = useState(aTexto(hoy))
  const [reporte, setReporte] = useState(null)
  const [error, setError] = useState("")
  const [cargando, setCargando] = useState(false)

  const generar = async (evento) => {
    evento.preventDefault()
    if (cargando) return
    if (!desde || !hasta) {
      setError("Elige la fecha de inicio y la fecha de fin.")
      return
    }
    if (desde > hasta) {
      setError("La fecha de inicio no puede ser posterior a la fecha de fin.")
      return
    }
    setCargando(true)
    setError("")
    try {
      setReporte(await obtenerDesempenoRepartidores(desde, hasta))
    } catch (err) {
      setError(mensajeDeError(err, "No se pudo generar el reporte."))
    } finally {
      setCargando(false)
    }
  }

  return (
    <AdminLayout titulo="Desempeño de repartidores">
      <form
        onSubmit={generar}
        className="flex flex-wrap items-end gap-4 rounded-xl border border-borde bg-white p-6"
      >
        <CampoTexto
          etiqueta="Fecha de inicio"
          type="date"
          value={desde}
          max={hasta || undefined}
          onChange={(e) => setDesde(e.target.value)}
          required
        />
        <CampoTexto
          etiqueta="Fecha de fin"
          type="date"
          value={hasta}
          min={desde || undefined}
          onChange={(e) => setHasta(e.target.value)}
          required
        />
        <Boton type="submit" disabled={cargando}>
          {cargando ? "Generando…" : "Generar reporte"}
        </Boton>
      </form>

      {error && <MensajeAlerta tipo="error">{error}</MensajeAlerta>}

      {reporte && (
        <section className="flex flex-col gap-3">
          <p className="text-sm text-texto-sec">
            Del {reporte.desde} al {reporte.hasta}. Solo incluye pedidos entregados; el tiempo va
            desde la confirmación del pedido hasta su entrega.
          </p>
          {reporte.total_entregados === 0 && (
            <MensajeAlerta tipo="info">No hay entregas en este período.</MensajeAlerta>
          )}
          <div className="overflow-x-auto rounded-xl border border-borde bg-white">
            <table className="w-full min-w-[480px] text-left text-sm">
              <thead className="border-b border-borde text-texto-sec">
                <tr>
                  <th className="px-4 py-2 font-medium">Repartidor</th>
                  <th className="px-4 py-2 text-right font-medium">Pedidos entregados</th>
                  <th className="px-4 py-2 text-right font-medium">Tiempo promedio de entrega</th>
                </tr>
              </thead>
              <tbody>
                {reporte.repartidores.length === 0 && (
                  <tr>
                    <td colSpan={3} className="px-4 py-3 text-texto-sec">
                      Todavía no hay repartidores en el negocio.
                    </td>
                  </tr>
                )}
                {reporte.repartidores.map((fila) => (
                  <tr key={fila.repartidor_id} className="border-t border-borde">
                    <td className="px-4 py-2 text-texto">
                      {fila.repartidor_nombre}
                      {!fila.activo && <span className="ml-2 text-xs text-texto-sec">(desactivado)</span>}
                      {fila.sedes.length > 0 && (
                        <span className="block text-xs text-texto-sec">{fila.sedes.join(", ")}</span>
                      )}
                    </td>
                    <td className="px-4 py-2 text-right text-texto">{fila.pedidos_entregados}</td>
                    <td className="px-4 py-2 text-right text-texto">
                      {minutos(fila.tiempo_promedio_entrega_min)}
                    </td>
                  </tr>
                ))}
              </tbody>
              <tfoot className="border-t-2 border-borde">
                <tr className="font-semibold text-texto">
                  <td className="px-4 py-2">Total</td>
                  <td className="px-4 py-2 text-right">{reporte.total_entregados}</td>
                  <td className="px-4 py-2 text-right">{minutos(reporte.tiempo_promedio_entrega_min)}</td>
                </tr>
              </tfoot>
            </table>
          </div>
        </section>
      )}
    </AdminLayout>
  )
}