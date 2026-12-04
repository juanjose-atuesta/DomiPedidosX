# Diagrama de arquitectura

DomiPedidosX es una aplicación web de dos capas que se comunican por HTTP: una interfaz de página única (SPA) hecha con React y una API REST hecha con Django REST Framework. La API guarda sus datos en una base de datos relacional.

## Vista general

```mermaid
flowchart LR
    subgraph NAV["Navegador del usuario"]
        SPA["Frontend SPA<br/>React + Vite + Tailwind CSS<br/>React Router y Axios"]
        MAPA["Leaflet<br/>mapas de zonas y direcciones"]
    end

    subgraph API["Backend: Django REST Framework"]
        AUTH["Autenticación JWT<br/>roles y permisos"]
        APPS["Aplicaciones de negocio<br/>(ver tabla de módulos)"]
        DOCS["Documentación de la API<br/>Swagger y ReDoc"]
    end

    DB[("Base de datos<br/>SQLite en desarrollo<br/>PostgreSQL desplegado")]
    CORREO["Correo electrónico<br/>consola en desarrollo"]
    OSM["OpenStreetMap<br/>mapas y Nominatim"]

    SPA -->|"JSON sobre HTTP<br/>token JWT en cada petición"| AUTH
    AUTH --> APPS
    APPS -->|"ORM de Django"| DB
    APPS -->|"correos por evento"| CORREO
    MAPA -->|"teselas del mapa"| OSM
    SPA -->|"búsqueda de direcciones"| OSM
    SPA --- MAPA
    DOCS -.->|"describe los endpoints"| APPS
```

## Capas y tecnologías

| Capa | Tecnología | Responsabilidad |
|---|---|---|
| Interfaz | React, Vite, Tailwind CSS, React Router | Pantallas por rol (cliente, operador, cocina, repartidor y administrador) y navegación |
| Comunicación | Axios | Peticiones a la API con el token JWT; renueva el token cuando vence |
| Mapas | Leaflet y react-leaflet con OpenStreetMap | Zonas de cobertura, ubicación de entrega y búsqueda de direcciones (Nominatim) |
| API | Python, Django y Django REST Framework | Reglas de negocio, validaciones y permisos por rol |
| Autenticación | JWT (djangorestframework-simplejwt) | Sesión sin estado con token de acceso de 60 minutos y renovación; bloqueo por intentos fallidos |
| Datos | SQLite en desarrollo local; PostgreSQL (Supabase) en el entorno desplegado | Persistencia mediante el ORM y migraciones de Django |
| Documentación de la API | drf-spectacular | Esquema OpenAPI, Swagger (`/api/docs/`) y ReDoc (`/api/redoc/`) |
| Pruebas | pytest y pytest-django | Pruebas automatizadas del backend |

## Módulos del backend

Cada módulo es una aplicación de Django dentro de `backend/apps/`.

| Módulo | Responsabilidad |
|---|---|
| `core` | Permisos por rol y utilidades comunes |
| `negocios` | Negocio al que pertenece cada administrador y sus parámetros |
| `usuarios` | Registro, login, roles, perfil, direcciones de entrega, personal y activación de cuentas |
| `sedes` | Sedes, horarios de atención y feriados |
| `menu` | Categorías, productos, opciones, combos y catálogo por sede |
| `inventario` | Existencias por sede, bloqueo de productos agotados y alertas de stock mínimo |
| `cobertura` | Zonas de cobertura con tarifa, tiempo y pedido mínimo, y franjas de capacidad |
| `pedidos` | Cotización, creación y estados del pedido, cancelación, control de capacidad y sede alterna |
| `repartos` | Asignación manual y automática de repartidores y ubicación durante la entrega |
| `promociones` | Promociones con vigencia y cupo máximo diario |
| `notificaciones` | Correos por evento y alertas administrativas |
| `reportes` | Ventas por sede y zona, ocupación de cocinas y analítica del panel |

## Flujo de una petición

1. El usuario inicia sesión en el frontend, que llama a `POST /api/auth/login/` y recibe un token JWT con su rol.
2. Cada petición posterior lleva el token en la cabecera `Authorization`. La API valida el token y comprueba que el rol tenga permiso para ese endpoint.
3. La aplicación de negocio correspondiente aplica las reglas (capacidad de la sede, cobertura, inventario, cupos) y lee o escribe en la base de datos.
4. Si el evento lo requiere (confirmar, cambiar de estado, cancelar o asignar un pedido), se envía un correo.
5. El frontend muestra la respuesta. El estado de los pedidos se mantiene actualizado consultando la API cada pocos segundos.

## Notas

- Los datos de cada negocio están separados: un administrador solo ve y gestiona las sedes, el personal y los pedidos de su propio negocio.
- En desarrollo, los correos se imprimen en la terminal del backend y la base de datos es un archivo SQLite local.
- El diagrama entidad-relación de la base de datos está en esta misma carpeta (`ESQUEMA_BASE_DATOS.md` y `domipedidosx_erd.mmd`).
