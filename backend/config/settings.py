"""
Django settings for config project (DomiPedidosX).

Los valores que cambian entre entornos (clave secreta, DEBUG, base de datos)
se leen del archivo backend/.env, que NO se sube a Git.
"""

from datetime import timedelta
from pathlib import Path

import environ

BASE_DIR = Path(__file__).resolve().parent.parent

env = environ.Env()
environ.Env.read_env(BASE_DIR / ".env")

# --- Seguridad ---------------------------------------------------------------
SECRET_KEY = env("SECRET_KEY")
DEBUG = env.bool("DEBUG", default=False)
ALLOWED_HOSTS = env.list("ALLOWED_HOSTS", default=[])

# --- Aplicaciones ------------------------------------------------------------
INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    # Terceros
    "rest_framework",
    "rest_framework_simplejwt",
    "drf_spectacular",
    "corsheaders",
    # Apps del proyecto
    "apps.core",
    "apps.negocios",
    "apps.usuarios",
    "apps.sedes",
    "apps.menu",
    "apps.inventario",
    "apps.cobertura",
    "apps.pedidos",
    "apps.repartos",
    "apps.promociones",
    "apps.notificaciones",
    "apps.reportes",
]

# Modelo de usuario propio: debe definirse ANTES de la primera migración
AUTH_USER_MODEL = "usuarios.User"

# --- Django REST Framework ---------------------------------------------------
REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": (
        "rest_framework_simplejwt.authentication.JWTAuthentication",
    ),
    "DEFAULT_PERMISSION_CLASSES": ("rest_framework.permissions.IsAuthenticated",),
    "DEFAULT_SCHEMA_CLASS": "drf_spectacular.openapi.AutoSchema",
}


# --- Documentación de la API (Swagger / OpenAPI) -------------------------------
SPECTACULAR_SETTINGS = {
    "TITLE": "DomiPedidosX API",
    "DESCRIPTION": (
        "API REST de DomiPedidosX: gestión de pedidos y domicilios para restaurantes. "
        "Para probar los endpoints protegidos: inicia sesión en POST /api/auth/login/, "
        "copia el token `access` y pulsa «Authorize» (el valor es solo el token)."
    ),
    "VERSION": "1.0.0",
    "SERVE_INCLUDE_SCHEMA": False,
    "REDOC_DIST": "https://cdn.jsdelivr.net/npm/redoc@2.1.5",
}

# --- JWT ---------------------------------------------------------------------
SIMPLE_JWT = {
    "ACCESS_TOKEN_LIFETIME": timedelta(minutes=60),  # Criterio: dura 60 min
    "REFRESH_TOKEN_LIFETIME": timedelta(days=7),
    "AUTH_HEADER_TYPES": ("Bearer",),
    "USER_ID_FIELD": "id",
    "USER_ID_CLAIM": "user_id",
}

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "corsheaders.middleware.CorsMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "config.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"

# --- Base de datos -----------------------------------------------------------
DATABASES = {
    "default": env.db("DATABASE_URL", default=f"sqlite:///{BASE_DIR / 'db.sqlite3'}")
}

if DATABASES["default"]["ENGINE"] == "django.db.backends.postgresql":
    DATABASES["default"].setdefault("OPTIONS", {})
    DATABASES["default"]["OPTIONS"]["sslmode"] = "require"
    DATABASES["default"]["CONN_MAX_AGE"] = 600

# --- Validación de contraseñas -----------------------------------------------
AUTH_PASSWORD_VALIDATORS = [
    {
        "NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"
    },
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

# --- Internacionalización ----------------------------------------------------
LANGUAGE_CODE = "es-co"
TIME_ZONE = "America/Bogota"
USE_I18N = True
USE_TZ = True

# --- Archivos estáticos ------------------------------------------------------

STATIC_URL = "static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
# --- Recuperación de contraseña ----------------------------------------------
# Vida del token de recuperación, en segundos (30 minutos).
PASSWORD_RESET_TIMEOUT = 1800

# --- Cuentas -----------------------------------------------------------------
# URL del frontend: se usa para armar los enlaces que se envían por correo.
FRONTEND_URL = env("FRONTEND_URL", default="http://localhost:5173").rstrip("/")
# Bloqueo temporal tras intentos fallidos de inicio de sesión (HU-1.2).
LOGIN_MAX_INTENTOS = 5
LOGIN_BLOQUEO_MINUTOS = 15
# Vigencia del enlace de activación del personal nuevo (HU-1.4).
ACTIVACION_CUENTA_HORAS = 24

# Solo desarrollo o demo: la API devuelve el enlace de activación para mostrarlo en
# pantalla. Quien lo ve puede activar esa cuenta, así que en producción va apagado.
MOSTRAR_ENLACE_ACTIVACION = env.bool("MOSTRAR_ENLACE_ACTIVACION", default=False)

# --- Correo ------------------------------------------------------------------
DEFAULT_FROM_EMAIL = env(
    "DEFAULT_FROM_EMAIL", default="DomiPedidosX <no-responder@domipedidosx.local>"
)
_EMAIL_HOST = env("EMAIL_HOST", default="")

if _EMAIL_HOST:
    MAILERS = {
        "default": {
            "BACKEND": "django.core.mail.backends.smtp.EmailBackend",
            "OPTIONS": {
                "host": _EMAIL_HOST,
                "port": env.int("EMAIL_PORT", default=2525),
                "username": env("EMAIL_HOST_USER", default=""),
                "password": env("EMAIL_HOST_PASSWORD", default=""),
                "use_tls": env.bool("EMAIL_USE_TLS", default=True),
            },
        }
    }
else:
    MAILERS = {
        "default": {
            "BACKEND": "django.core.mail.backends.console.EmailBackend",
        }
    }
# --- CORS --------------------------------------------------------------------
CORS_ALLOWED_ORIGINS = env.list("CORS_ALLOWED_ORIGINS", default=[])
# --- CORS y CSRF -------------------------------------------------------------
CORS_ALLOWED_ORIGINS = env.list("CORS_ALLOWED_ORIGINS", default=[])
CSRF_TRUSTED_ORIGINS = env.list("CSRF_TRUSTED_ORIGINS", default=[])
