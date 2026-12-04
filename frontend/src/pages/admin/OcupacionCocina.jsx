import { useEffect, useState } from "react"
import AdminLayout from "../../layouts/AdminLayout"
import MensajeAlerta from "../../components/MensajeAlerta"
import { obtenerOcupacionCocina } from "../../api/reportes"
import { mensajeDeError } from "../../utils/errores"

const INTERVALO_MS = 60000

function colorBarra(sede) {
  if (sede.porcentaje >= 100) return "bg-error"
  if (sede.en_alerta) return "bg-ambar"
  return "bg-exito"
}

function FilaSede({ sede }) {
  const sinTope = sede.porcentaje === null
  return (
    <li className="flex flex-col gap-2 rounded-xl border border-borde bg-white p-4">
      <div className="flex items-baseline justify-between gap-4">
        <span className="font-semibold text-texto">{sede.sede_nombre}</span>
        {sinTope ? (
          <span className="text-sm text-texto-sec">Sin tope configurado</span>
        ) : (
          <span className="text-lg font-semibold text-texto">{sede.porcentaje}%</span>
        )}
      </div>
      {!sinTope && (
        <div
          role="progressbar"
          aria-valuenow={sede.porcentaje}
          aria-valuemin={0}
          aria-valuemax={100}
          className="h-3 overflow-hidden rounded-full bg-borde"
        >
          <div
            className={`h-full ${colorBarra(sede)}`}
            style={{ width: `${Math.min(sede.porcentaje, 100)}%` }}
          />
        </div>
      )}
      <p className="text-sm text-texto-sec">
        {sinTope
          ? `${sede.en_curso} pedidos en curso`
          : `${sede.en_curso} de ${sede.tope} pedidos en curso`}
      </p>
    </li>
  )
}

// Ocupación de la cocina de cada sede, actualizada cada 60 segundos (HU-10.3).
export default function OcupacionCocina() {
  const [datos, setDatos] = useState(null)
  const [error, setError] = useState("")

  useEffect(() => {
    let vigente = true
    const cargar = () =>
      obtenerOcupacionCocina()
        .then((respuesta) => {
          if (!vigente) return
          setDatos(respuesta)
          setError("")
        })
        .catch((err) => {
          if (vigente) setError(mensajeDeError(err, "No se pudo cargar la ocupación de las cocinas."))
        })

    cargar()
    const temporizador = setInterval(cargar, INTERVALO_MS)
    return () => {
      vigente = false
      clearInterval(temporizador)
    }
  }, [])

  return (
    <AdminLayout titulo="Ocupación de cocinas">
      {error && <MensajeAlerta tipo="error">{error}</MensajeAlerta>}
      {!datos && !error && <p className="text-texto-sec">Cargando…</p>}
      {datos && (
        <section className="flex flex-col gap-3">
          <p className="text-sm text-texto-sec">
            Pedidos en curso sobre el tope de la franja actual. Se actualiza cada 60 segundos.
          </p>
          {datos.sedes.length === 0 ? (
            <MensajeAlerta tipo="info">No hay sedes activas.</MensajeAlerta>
          ) : (
            <ul className="flex flex-col gap-3">
              {datos.sedes.map((sede) => (
                <FilaSede key={sede.sede_id} sede={sede} />
              ))}
            </ul>
          )}
        </section>
      )}
    </AdminLayout>
  )
}