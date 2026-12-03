// Búsqueda de direcciones con Nominatim (OpenStreetMap): gratuito y sin clave,
// pensado para pocas consultas (máximo una por segundo).
const BASE = "https://nominatim.openstreetmap.org"
const MARGEN_GRADOS = 0.25

async function consultar(ruta, parametros) {
  const consulta = new URLSearchParams({ format: "jsonv2", "accept-language": "es", ...parametros })
  const respuesta = await fetch(`${BASE}/${ruta}?${consulta}`)
  if (!respuesta.ok) throw new Error("No se pudo consultar el servicio de direcciones.")
  return respuesta.json()
}

// Primer resultado para un texto, dando preferencia a lo que esté cerca de `cerca` ([lat, lng]).
async function primerResultado(texto, [lat, lng]) {
  const viewbox = [lng - MARGEN_GRADOS, lat + MARGEN_GRADOS, lng + MARGEN_GRADOS, lat - MARGEN_GRADOS].join(",")
  const resultados = await consultar("search", { q: texto, countrycodes: "co", limit: "1", viewbox })
  const resultado = resultados[0]
  return resultado ? [Number(resultado.lat), Number(resultado.lon)] : null
}

// Busca una dirección escrita. Devuelve { posicion, aproximada } o null si no la encuentra.
// Con `permitirAproximada`, si no aparece el número, se prueba solo con la calle.
export async function buscarDireccion(texto, cerca, { permitirAproximada = true } = {}) {
  const exacta = await primerResultado(texto, cerca)
  if (exacta) return { posicion: exacta, aproximada: false }

  const calle = texto.split("#")[0].trim()
  if (permitirAproximada && calle && calle !== texto) {
    const aproximada = await primerResultado(calle, cerca)
    if (aproximada) return { posicion: aproximada, aproximada: true }
  }
  return null
}

// Calle (y número, si existe) del punto [lat, lng]. Devuelve "" si no hay calle cerca.
export async function direccionDePunto([lat, lng]) {
  const resultado = await consultar("reverse", {
    lat: String(lat),
    lon: String(lng),
    zoom: "18",
    addressdetails: "1",
  })
  const dato = resultado?.address
  if (!dato) return ""
  const via = dato.road || dato.pedestrian || dato.footway || ""
  return via ? [via, dato.house_number].filter(Boolean).join(" ") : ""
}