import { useEffect, useLayoutEffect, useRef, useState } from "react"
import { NavLink, useLocation } from "react-router-dom"
import { useAuth } from "../context/auth-context"
import { tieneRol } from "../utils/roles"

const GRUPOS = [
  {
    titulo: "Administración",
    enlaces: [
      { texto: "Usuarios", ruta: "/admin/usuarios", roles: ["admin"] },
      { texto: "Sedes", ruta: "/admin/sedes", roles: ["admin"] },
      { texto: "Feriados", ruta: "/admin/feriados", roles: ["admin"] },
      { texto: "Correos", ruta: "/admin/correos", roles: ["admin"] },
      { texto: "Capacidad", ruta: "/admin/capacidad", roles: ["admin"] },
    ],
  },
  {
    titulo: "Operación",
    enlaces: [
      { texto: "Pedidos", ruta: "/operador/pedidos", roles: ["operador", "admin"] },
      { texto: "Tablero de cocina", ruta: "/cocina", roles: ["cocina", "operador", "admin"] },
      { texto: "Franjas de capacidad", ruta: "/operador/capacidad", roles: ["operador"] },
      { texto: "Ocupación de cocinas", ruta: "/admin/ocupacion", roles: ["admin"] },
      { texto: "Buscar pedidos", ruta: "/admin/pedidos", roles: ["admin"] },
      { texto: "Buscar clientes", ruta: "/admin/clientes", roles: ["admin"] },
    ],
  },
  {
    titulo: "Menú",
    enlaces: [
      { texto: "Categorías", ruta: "/operador/categorias", roles: ["operador", "admin"] },
      { texto: "Productos", ruta: "/operador/productos", roles: ["operador", "admin"] },
      { texto: "Promociones", ruta: "/operador/promociones", roles: ["operador", "admin"] },
      { texto: "Inventario", ruta: "/operador/inventario", roles: ["operador", "admin"] },
    ],
  },
  {
    titulo: "Reportes",
    enlaces: [
      { texto: "Pedidos y ventas del día", ruta: "/admin/pedidos-ventas-dia", roles: ["admin"] },
      { texto: "Ventas por sede y zona", ruta: "/admin/reportes/ventas-sede-zona", roles: ["admin"] },
      {
        texto: "Ventas por producto y categoría",
        ruta: "/admin/reportes/ventas-producto-categoria",
        roles: ["admin"],
      },
      {
        texto: "Desempeño de repartidores",
        ruta: "/admin/reportes/desempeno-repartidores",
        roles: ["admin"],
      },
    ],
  },
]

// Con pocas opciones (por ejemplo, cocina) no vale la pena agrupar.
const MINIMO_PARA_AGRUPAR = 6

const BASE = "flex w-full items-center rounded-lg px-4 py-2 text-base font-semibold"

// Cada página monta su propia barra, así que el scroll y los grupos abiertos se
// guardan fuera del componente para que sobrevivan al cambiar de página.
let scrollGuardado = 0
let gruposAbiertos = []

function contieneRuta(grupo, pathname) {
  return grupo.enlaces.some(({ ruta }) => pathname === ruta || pathname.startsWith(`${ruta}/`))
}

function Enlace({ texto, ruta }) {
  return (
    <NavLink
      to={ruta}
      className={({ isActive }) =>
        `${BASE} ${isActive ? "bg-ambar text-texto" : "text-white hover:bg-white/10"}`
      }
    >
      {texto}
    </NavLink>
  )
}

export default function BarraLateral() {
  const { usuario, logout } = useAuth()
  const { pathname } = useLocation()
  const barra = useRef(null)

  const grupos = GRUPOS.map((grupo) => ({
    ...grupo,
    enlaces: grupo.enlaces.filter(({ roles }) => tieneRol(usuario, roles)),
  })).filter((grupo) => grupo.enlaces.length > 0)
  const total = grupos.reduce((suma, grupo) => suma + grupo.enlaces.length, 0)
  const agrupar = total > MINIMO_PARA_AGRUPAR

  // El grupo de la página actual siempre empieza abierto, junto con los que el usuario dejó abiertos.
  const [abiertos, setAbiertos] = useState(() => {
    const actual = grupos.find((grupo) => contieneRuta(grupo, pathname))
    return actual ? [...new Set([...gruposAbiertos, actual.titulo])] : gruposAbiertos
  })

  useLayoutEffect(() => {
    if (barra.current) barra.current.scrollTop = scrollGuardado
  }, [])

  useEffect(() => {
    gruposAbiertos = abiertos
  }, [abiertos])

  const alternar = (titulo) =>
    setAbiertos((actuales) =>
      actuales.includes(titulo) ? actuales.filter((t) => t !== titulo) : [...actuales, titulo],
    )

  return (
    <aside
      ref={barra}
      onScroll={(e) => {
        scrollGuardado = e.currentTarget.scrollTop
      }}
      className="sticky top-0 flex h-screen w-60 shrink-0 flex-col gap-2 overflow-y-auto bg-vino p-4"
    >
      <p className="font-titulo text-[28px] font-semibold leading-9 text-white">DomiPedidosX</p>
      {usuario?.negocio && (
        <p className="truncate text-sm text-white/80">{usuario.negocio.nombre}</p>
      )}
      <nav className="flex flex-col gap-1">
        {agrupar
          ? grupos.map((grupo) => {
              const abierto = abiertos.includes(grupo.titulo)
              return (
                <div key={grupo.titulo} className="flex flex-col gap-1">
                  <button
                    type="button"
                    aria-expanded={abierto}
                    onClick={() => alternar(grupo.titulo)}
                    className="flex w-full items-center justify-between rounded-lg px-4 py-2 text-sm font-semibold uppercase tracking-wide text-white/70 hover:bg-white/10"
                  >
                    {grupo.titulo}
                    <span aria-hidden="true" className={`text-lg transition-transform ${abierto ? "rotate-90" : ""}`}>
                      ›
                    </span>
                  </button>
                  {abierto && (
                    <div className="flex flex-col gap-1">
                      {grupo.enlaces.map(({ texto, ruta }) => (
                        <Enlace key={ruta} texto={texto} ruta={ruta} />
                      ))}
                    </div>
                  )}
                </div>
              )
            })
          : grupos
              .flatMap((grupo) => grupo.enlaces)
              .map(({ texto, ruta }) => <Enlace key={ruta} texto={texto} ruta={ruta} />)}
      </nav>
      <button
        type="button"
        onClick={logout}
        className={`${BASE} mt-auto text-left text-white hover:bg-white/10`}
      >
        Cerrar sesión
      </button>
    </aside>
  )
}
