"""
URL configuration for config project.
"""

from django.contrib import admin
from django.urls import path, include
from drf_spectacular.views import SpectacularAPIView, SpectacularRedocView, SpectacularSwaggerView

urlpatterns = [
    path("admin/", admin.site.urls),
    # Documentación de la API: esquema OpenAPI, Swagger UI y ReDoc
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    path("api/docs/", SpectacularSwaggerView.as_view(url_name="schema"), name="swagger-ui"),
    path("api/redoc/", SpectacularRedocView.as_view(url_name="schema"), name="redoc"),
    # Autenticación JWT (login y refresh) - Esto usa auth_urls.py
    path("api/auth/", include("apps.usuarios.auth_urls")),
    # Tus endpoints y los de los demás en usuarios
    path("api/usuarios/", include("apps.usuarios.urls")),
    # Configuración del negocio (porcentaje de alerta de capacidad)
    path("api/negocios/", include("apps.negocios.urls")),
    # Gestión de sedes y sus horarios de atención
    path("api/sedes/", include("apps.sedes.urls")),
    # Catálogo del menú: categorías, productos y grupos de opciones
    path("api/menu/", include("apps.menu.urls")),
    # Promociones con vigencia y cupo diario
    path("api/promociones/", include("apps.promociones.urls")),
    # Disponibilidad e inventario por sede
    path("api/inventario/", include("apps.inventario.urls")),
    # Zonas de cobertura de cada sede (radio o polígono)
    path("api/cobertura/", include("apps.cobertura.urls")),
    # Creación y confirmación de pedidos con descuento de inventario
    path("api/pedidos/", include("apps.pedidos.urls")),
    # Repartidores: estado, asignación manual y automática
    path("api/repartos/", include("apps.repartos.urls")),
    # Configuración de correos por evento
    path("api/notificaciones/", include("apps.notificaciones.urls")),
    # Reportes del administrador
    path("api/reportes/", include("apps.reportes.urls")),
]
