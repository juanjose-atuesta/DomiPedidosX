import api from "./cliente"

// Reporte de ventas por sede y zona en un período (fechas AAAA-MM-DD, ambas incluidas).
export async function obtenerVentasSedeZona(desde, hasta) {
  const { data } = await api.get("/reportes/ventas-sede-zona/", { params: { desde, hasta } })
  return data
}

// Ocupación de la cocina de cada sede activa en este momento (HU-10.3).
export async function obtenerOcupacionCocina() {
  const { data } = await api.get("/reportes/ocupacion-cocina/")
  return data
}

// Ventas de cada producto agrupadas por categoría en un período (HU-10.4).
export async function obtenerVentasProductoCategoria(desde, hasta) {
  const { data } = await api.get("/reportes/ventas-producto-categoria/", { params: { desde, hasta } })
  return data
}

// Tiempo promedio de entrega y cancelaciones de los pedidos de hoy (HU-10.2).
// `sede` es opcional: sin ella se suman todas las sedes del negocio.
export async function obtenerEntregasCancelacionesDia(sede) {
  const { data } = await api.get("/reportes/entregas-cancelaciones-dia/", {
    params: sede ? { sede } : {},
  })
  return data
}


// Desempeño de repartidores en un período: pedidos entregados y tiempo promedio (HU-10.6).
export async function obtenerDesempenoRepartidores(desde, hasta) {
  const { data } = await api.get("/reportes/desempeno-repartidores/", { params: { desde, hasta } })
  return data
}