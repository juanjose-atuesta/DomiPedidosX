import { useState } from "react"
import Boton from "./Boton"

// Enlace de activación de una cuenta con botón para copiarlo. Solo aparece cuando el
// backend lo devuelve (MOSTRAR_ENLACE_ACTIVACION=True, en desarrollo o demos).
export default function EnlaceActivacion({ enlace }) {
  const [copiado, setCopiado] = useState(false)

  const copiar = async () => {
    try {
      await navigator.clipboard.writeText(enlace)
      setCopiado(true)
      setTimeout(() => setCopiado(false), 2000)
    } catch {
      // Si el navegador no deja copiar, se puede seleccionar el texto del campo a mano.
    }
  }

  return (
    <div className="flex flex-col gap-2 rounded-xl border border-borde bg-white p-4">
      <p className="text-sm text-texto-sec">
        Enlace de activación. Compártelo con la persona; funciona una sola vez y vence en 24 horas.
      </p>
      <div className="flex flex-wrap items-center gap-3">
        <input
          readOnly
          value={enlace}
          aria-label="Enlace de activación"
          onFocus={(evento) => evento.target.select()}
          className="min-w-0 flex-1 rounded-lg border border-borde px-3 py-2 text-sm text-texto"
        />
        <Boton tipo="secundario" onClick={copiar}>
          {copiado ? "¡Copiado!" : "Copiar enlace"}
        </Boton>
      </div>
    </div>
  )
}