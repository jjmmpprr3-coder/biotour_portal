"""
Configuración del proyecto BioTour · Portal Público y Gestión (Grupo 4).

Los datos sensibles (contraseñas, claves de servicios externos) NO se escriben aquí:
se leen desde el archivo .env, que no se sube a GitHub (ver .env.example).
"""
import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / '.env')


def env_bool(nombre, defecto=False):
    return os.getenv(nombre, str(defecto)).strip().lower() in ('1', 'true', 'si', 'sí', 'yes')


# ---------------------------------------------------------------- Seguridad
SECRET_KEY = os.getenv('DJANGO_SECRET_KEY', 'solo-para-desarrollo-cambiar-en-produccion')
DEBUG = env_bool('DJANGO_DEBUG', True)
ALLOWED_HOSTS = [h.strip() for h in os.getenv('DJANGO_ALLOWED_HOSTS', '127.0.0.1,localhost').split(',') if h.strip()]
CSRF_TRUSTED_ORIGINS = [o.strip() for o in os.getenv('DJANGO_CSRF_TRUSTED_ORIGINS', '').split(',') if o.strip()]

# ---------------------------------------------------------------- Aplicaciones
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'django.contrib.humanize',
    'rest_framework',
    # Módulos de la subdivisión Portal Público y Gestión
    'apps.cuentas',
    'apps.catalogos',
    'apps.afiliacion',
    'apps.emprendimientos',
    'apps.membresias',
    'apps.contenido',
    'apps.calidad',
    'apps.avisos',
    'apps.estadisticas',
    'apps.portal',
    'apps.panel',
    'apps.api',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    # WhiteNoise entrega los estilos e imágenes del sitio cuando DEBUG está desactivado (producción).
    'whitenoise.middleware.WhiteNoiseMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.locale.LocaleMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'config.urls'
WSGI_APPLICATION = 'config.wsgi.application'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

# ---------------------------------------------------------------- Base de datos (MySQL / MariaDB de XAMPP)
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': os.getenv('DB_NAME', 'biotour_portal'),
        'USER': os.getenv('DB_USER', 'root'),
        'PASSWORD': os.getenv('DB_PASSWORD', ''),
        'HOST': os.getenv('DB_HOST', '127.0.0.1'),
        'PORT': os.getenv('DB_PORT', '3306'),
        'OPTIONS': {
            'charset': 'utf8mb4',
            'init_command': "SET sql_mode='STRICT_TRANS_TABLES'",
        },
    }
}
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# ---------------------------------------------------------------- Autenticación
AUTH_USER_MODEL = 'cuentas.Usuario'
LOGIN_URL = 'cuentas:login'
LOGIN_REDIRECT_URL = 'portal:inicio'
LOGOUT_REDIRECT_URL = 'portal:inicio'

# Argon2 es el algoritmo recomendado por OWASP para guardar contraseñas.
PASSWORD_HASHERS = [
    'django.contrib.auth.hashers.Argon2PasswordHasher',
    'django.contrib.auth.hashers.PBKDF2PasswordHasher',
]

AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator', 'OPTIONS': {'min_length': 8}},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]

# ---------------------------------------------------------------- Cookies y cabeceras de seguridad
SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_AGE = 60 * 60 * 8          # la sesión dura 8 horas
CSRF_COOKIE_HTTPONLY = True
X_FRAME_OPTIONS = 'DENY'
SECURE_CONTENT_TYPE_NOSNIFF = True
SECURE_REFERRER_POLICY = 'same-origin'
if not DEBUG:
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    SECURE_SSL_REDIRECT = env_bool('DJANGO_SSL_REDIRECT', True)
    SECURE_HSTS_SECONDS = 60 * 60 * 24 * 30

# ---------------------------------------------------------------- Idioma y zona horaria
LANGUAGE_CODE = 'es'
LANGUAGES = [('es', 'Español'), ('en', 'English'), ('pt', 'Português')]
LOCALE_PATHS = [BASE_DIR / 'locale']
TIME_ZONE = 'America/Santiago'
USE_I18N = True
USE_TZ = True

# ---------------------------------------------------------------- Archivos estáticos y almacenamiento de objetos
STATIC_URL = 'static/'
STATICFILES_DIRS = [BASE_DIR / 'static']
STATIC_ROOT = BASE_DIR / 'staticfiles'
MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'

# Fotos, videos y documentos (datos no estructurados).
# Sin credenciales se guardan en la carpeta media/ (desarrollo).
# Con USE_OBJECT_STORAGE=1 se guardan en un almacenamiento de objetos compatible con S3 (Backblaze B2).
USE_OBJECT_STORAGE = env_bool('USE_OBJECT_STORAGE', False)
STORAGES = {
    'default': {'BACKEND': 'django.core.files.storage.FileSystemStorage'},
    'staticfiles': {'BACKEND': 'django.contrib.staticfiles.storage.StaticFilesStorage'},
}
if not DEBUG:
    # En producción los archivos estáticos se sirven comprimidos (gzip) con WhiteNoise.
    STORAGES['staticfiles'] = {'BACKEND': 'whitenoise.storage.CompressedStaticFilesStorage'}
if USE_OBJECT_STORAGE:
    STORAGES['default'] = {
        'BACKEND': 'storages.backends.s3.S3Storage',
        'OPTIONS': {
            'bucket_name': os.getenv('OBJECT_STORAGE_BUCKET'),
            'endpoint_url': os.getenv('OBJECT_STORAGE_ENDPOINT'),
            'access_key': os.getenv('OBJECT_STORAGE_ACCESS_KEY'),
            'secret_key': os.getenv('OBJECT_STORAGE_SECRET_KEY'),
            'region_name': os.getenv('OBJECT_STORAGE_REGION', 'auto'),
            'custom_domain': os.getenv('OBJECT_STORAGE_PUBLIC_DOMAIN') or None,
            'file_overwrite': False,
            'default_acl': None,
            # Bucket privado: el portal muestra cada archivo con un enlace firmado que vence en 1 hora.
            'querystring_auth': env_bool('OBJECT_STORAGE_PRIVADO', True),
            'querystring_expire': 3600,
        },
    }

# Límite de tamaño de archivos subidos (validado también en los formularios)
MAX_FOTO_MB = 5
MAX_VIDEO_MB = 50
MAX_DOCUMENTO_MB = 5
DATA_UPLOAD_MAX_MEMORY_SIZE = 10 * 1024 * 1024

# ---------------------------------------------------------------- Correo
EMAIL_BACKEND = os.getenv('EMAIL_BACKEND', 'django.core.mail.backends.console.EmailBackend')
EMAIL_HOST = os.getenv('EMAIL_HOST', '')
EMAIL_PORT = int(os.getenv('EMAIL_PORT', '587'))
EMAIL_HOST_USER = os.getenv('EMAIL_HOST_USER', '')
EMAIL_HOST_PASSWORD = os.getenv('EMAIL_HOST_PASSWORD', '')
EMAIL_USE_TLS = env_bool('EMAIL_USE_TLS', True)
DEFAULT_FROM_EMAIL = os.getenv('DEFAULT_FROM_EMAIL', 'BioTour <no-responder@biotour.cl>')

# ---------------------------------------------------------------- Pasarela de pago (membresías)
PASARELA_PAGO = os.getenv('PASARELA_PAGO', 'SIMULADA')   # SIMULADA o MERCADO_PAGO
MERCADOPAGO_ACCESS_TOKEN = os.getenv('MERCADOPAGO_ACCESS_TOKEN', '')
SITIO_URL = os.getenv('SITIO_URL', 'http://127.0.0.1:8000')

# ---------------------------------------------------------------- Integración con el módulo de Reservas
RESERVAS_API_TOKEN = os.getenv('RESERVAS_API_TOKEN', '')

REST_FRAMEWORK = {
    'DEFAULT_RENDERER_CLASSES': ['rest_framework.renderers.JSONRenderer'],
    'DEFAULT_THROTTLE_CLASSES': ['rest_framework.throttling.AnonRateThrottle'],
    'DEFAULT_THROTTLE_RATES': {'anon': '120/min'},
}

# ---------------------------------------------------------------- Registro de eventos (monitoreo)
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'simple': {'format': '{asctime} [{levelname}] {name}: {message}', 'style': '{'},
    },
    'handlers': {
        'consola': {'class': 'logging.StreamHandler', 'formatter': 'simple'},
        'archivo': {
            'class': 'logging.handlers.RotatingFileHandler',
            'filename': BASE_DIR / 'logs' / 'biotour.log',
            'maxBytes': 2 * 1024 * 1024,
            'backupCount': 3,
            'formatter': 'simple',
            'encoding': 'utf-8',
        },
    },
    'loggers': {
        'django': {'handlers': ['consola', 'archivo'], 'level': 'WARNING'},
        'biotour': {'handlers': ['consola', 'archivo'], 'level': 'INFO'},
    },
}
