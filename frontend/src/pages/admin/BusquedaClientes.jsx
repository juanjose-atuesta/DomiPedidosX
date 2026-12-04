import { useState } from "react"
import AdminLayout from "../../layouts/AdminLayout"
import Boton from "../../components/Boton"
import CampoTexto from "../../components/CampoTexto"
import EtiquetaEstado from "../../components/EtiquetaEstado"
import MensajeAlerta from "../../components/MensajeAlerta"
import { listarPedidos } from "../../api/pedidos"
import { buscarClientesAdmin } from "../../api/usuarios"
import { mensajeDeError } from "../../utils/errores"
import { formatearFechaHora, moneda } from "../../utils/formato"
import { ETIQUETA_ESTADO } from "../../utils/pedidos"

// Búsqueda de clientes por nombre, correo o teléfono, con su historial de pedidos (HU-10.8).
export default function BusquedaClientes() {
  const [texto, setTexto] = useState("")
  const [clientes, setClientes] = useState(null)
  const [cargando, setCargando] = useState(false)
  const [error, setError] = useState("")
  const [elegido, setElegido] = useState(null)
  const [pedidos, setPedidos] = useState([])
  const [cargandoPedidos, setCargandoPedidos] = useState(false)
  const [errorPedidos, setErrorPedidos] = useState("")

  const buscar = async (evento) => {
    evento.preventDefault()
    if (cargando) return
    if (!texto.trim()) {
      setError("Escribe un nombre, correo o teléfono.")
      return
    }
    setCargando(true)
    setError("")
    setElegido(null)
    try {
      setClientes(await buscarClientesAdmin(texto))
    } catch (err) {
      setClientes(null)
      setError(mensajeDeError(err, "No se pudo buscar a los clientes."))
    } finally {
      setCargando(false)
    }
  }

  const verPedidos = async (cliente) => {
    setElegido(cliente)
    setPedidos([])
    setErrorPedidos("")
    setCargandoPedidos(true)
    try {
      setPedidos(await listarPedidos({ cliente: cliente.id }))
    } catch (err) {
      setErrorPedidos(mensajeDeError(err, "No se pudo cargar el historial de pedidos."))
    } finally {
      setCargandoPedidos(false)
    }
  }

  return (
    <AdminLayout titulo="Buscar clientes">
      <form
        onSubmit={buscar}
        className="flex flex-wrap items-end gap-4 rounded-xl border border-borde bg-white p-6"
      >
        <CampoTexto
          etiqueta="Nombre, correo o teléfono"
          placeholder="Ej. Ana, ana@correo.com o 3001112233"
          value={texto}
          onChange={(e) => {
            setTexto(e.target.value)
            setError("")
          }}
        />
        <Boton type="submit" disabled={cargando}>
          {cargando ? "Buscando…" : "Buscar"}
        </Boton>
      </form>

      {error && <MensajeAlerta tipo="error">{error}</MensajeAlerta>}

      {clientes && clientes.length === 0 && (
        <MensajeAlerta tipo="info">No encontramos clientes con esa búsqueda.</MensajeAlerta>
      )}

      {clientes && clientes.length > 0 && (
        <div className="overflow-x-auto rounded-xl border border-borde bg-white">
          <table className="w-full min-w-[640px] text-left text-sm">
            <thead className="border-b border-borde text-texto-sec">
              <tr>
                <th className="px-4 py-2 font-medium">Nombre</th>
                <th className="px-4 py-2 font-medium">Correo</th>
                <th className="px-4 py-2 font-medium">Teléfono</th>
                <th className="px-4 py-2 font-medium">Cuenta</th>
                <th className="px-4 py-2 text-right font-medium">Pedidos</th>
                <th className="px-4 py-2" />
              </tr>
            </thead>
            <tbody>
              {clientes.map((cliente) => (
                <tr key={cliente.id} className="border-t border-borde">
                  <td className="px-4 py-2 text-texto">
                    {`${cliente.nombre} ${cliente.apellido}`.trim()}
                  </td>
                  <td className="px-4 py-2 text-texto">{cliente.email}</td>
                  <td className="px-4 py-2 text-texto">{cliente.telefono}</td>
                  <td className="px-4 py-2 text-texto">
                    {cliente.estado_cuenta === "activa" ? "Activa" : "Desactivada"}
                  </td>
                  <td className="px-4 py-2 text-right text-texto">{cliente.total_pedidos}</td>
                  <td className="px-4 py-2 text-right">
                    <Boton tipo="secundario" pequeno onClick={() => verPedidos(cliente)}>
                      Ver pedidos
                    </Boton>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {elegido && (
        <section className="flex flex-col gap-3 rounded-xl border border-borde bg-white p-6">
          <h2 className="font-titulo text-xl font-semibold text-texto">
            Pedidos de {`${elegido.nombre} ${elegido.apellido}`.trim()}
          </h2>
          {errorPedidos && <MensajeAlerta tipo="error">{errorPedidos}</MensajeAlerta>}
          {cargandoPedidos && <p className="text-sm text-texto-sec">Cargando pedidos…</p>}
          {!cargandoPedidos && !errorPedidos && pedidos.length === 0 && (
            <p className="text-sm text-texto-sec">Este cliente no tiene pedidos.</p>
          )}
          {pedidos.length > 0 && (
            <div className="overflow-x-auto">
              <table className="w-full min-w-[520px] text-left text-sm">
                <thead className="border-b border-borde text-texto-sec">
                  <tr>
                    <th className="px-4 py-2 font-medium">Pedido</th>
                    <th className="px-4 py-2 font-medium">Fecha</th>
                    <th className="px-4 py-2 font-medium">Sede</th>
                    <th className="px-4 py-2 font-medium">Estado</th>
                    <th className="px-4 py-2 text-right font-medium">Total</th>
                  </tr>
                </thead>
                <tbody>
                  {pedidos.map((pedido) => (
                    <tr key={pedido.id} className="border-t border-borde">
                      <td className="px-4 py-2 font-semibold text-texto">#{pedido.id}</td>
                      <td className="px-4 py-2 text-texto">{formatearFechaHora(pedido.creado_en)}</td>
                      <td className="px-4 py-2 text-texto">{pedido.sede_nombre}</td>
                      <td className="px-4 py-2">
                        <EtiquetaEstado estado={ETIQUETA_ESTADO[pedido.estado]} />
                      </td>
                      <td className="px-4 py-2 text-right text-texto">{moneda(pedido.total)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </section>
      )}
    </AdminLayout>
  )
}