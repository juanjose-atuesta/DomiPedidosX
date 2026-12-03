from django.urls import path
from .views import (
    # Develop
    RegistroClienteView,
    RegistroNegocioView,
    LoginView,
    MeView,
    RegistroPersonalView,
    SolicitarPasswordResetView,
    ConfirmarPasswordResetView,
    # Tuyas
    DesactivarUsuarioView,
    UsuarioListAdminView,
    CambiarRolView,
    DireccionListCreateView,
    DireccionDetailView,
    ClienteBusquedaView,
    ActivarCuentaView,
    ReenviarActivacionView,
    DesactivarMiCuentaView,
    ClienteBusquedaAdminView,
)

urlpatterns = [
    # Rutas de Develop
    path("registro/", RegistroClienteView.as_view(), name="registro_cliente"),
    path("registro-negocio/", RegistroNegocioView.as_view(), name="registro_negocio"),
    path("login/", LoginView.as_view(), name="login"),
    path("me/", MeView.as_view(), name="usuario_me"),
    path("me/desactivar/", DesactivarMiCuentaView.as_view(), name="desactivar_mi_cuenta"),
    path("activar-cuenta/", ActivarCuentaView.as_view(), name="activar_cuenta"),
    path(
        "activar-cuenta/<str:token>/",
        ActivarCuentaView.as_view(),
        name="activar_cuenta_token",
    ),
    path("personal/", RegistroPersonalView.as_view(), name="registro_personal"),
    path(
        "password-reset/",
        SolicitarPasswordResetView.as_view(),
        name="solicitar_password_reset",
    ),
    path(
        "password-reset/confirmar/",
        ConfirmarPasswordResetView.as_view(),
        name="confirmar_password_reset",
    ),
    # Tus rutas
    path("usuarios/", UsuarioListAdminView.as_view(), name="listar-usuarios"),
    path("usuarios/<uuid:pk>/desactivar/", DesactivarUsuarioView.as_view(), name="desactivar-usuario"),
    path("usuarios/<uuid:pk>/cambiar-rol/", CambiarRolView.as_view(), name="cambiar-rol"),
    path(
        "usuarios/<uuid:pk>/reenviar-activacion/",
        ReenviarActivacionView.as_view(),
        name="reenviar-activacion",
    ),
    path("direcciones/", DireccionListCreateView.as_view(), name="direcciones"),
    path("direcciones/<uuid:pk>/", DireccionDetailView.as_view(), name="direccion_detail"),
    path("clientes/", ClienteBusquedaView.as_view(), name="clientes_busqueda"),
    path("clientes/buscar/", ClienteBusquedaAdminView.as_view(), name="clientes_busqueda_admin"),
]
