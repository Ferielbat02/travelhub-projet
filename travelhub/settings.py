"""
Django settings for travelhub project.
Réglages pour le PC (développement) ET pour Render (en ligne).
"""

from pathlib import Path
from datetime import timedelta
import os
import dj_database_url                                       # lit l'adresse de la base en une ligne

# Build paths inside the project like this: BASE_DIR / 'subdir'.
BASE_DIR = Path(__file__).resolve().parent.parent


# ===== SÉCURITÉ =====

SECRET_KEY = os.environ.get("DJANGO_SECRET_KEY")              # jamais écrite dans le code

EN_LIGNE = "RENDER" in os.environ                             # Render ajoute la variable RENDER tout seul
DEBUG = not EN_LIGNE                                          # True sur le PC, False en ligne

ALLOWED_HOSTS = ["localhost", "127.0.0.1"]                    # adresses autorisées sur le PC
RENDER_HOST = os.environ.get("RENDER_EXTERNAL_HOSTNAME")      # ex. travelhub-projet.onrender.com (donné par Render)
if RENDER_HOST:
    ALLOWED_HOSTS.append(RENDER_HOST)                         # on autorise aussi l'adresse Render

if EN_LIGNE:
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https") # Render passe par HTTPS
    CSRF_TRUSTED_ORIGINS = [f"https://{RENDER_HOST}"]         # pour que l'admin marche en ligne
    SESSION_COOKIE_SECURE = True                              # cookies envoyés seulement en HTTPS
    CSRF_COOKIE_SECURE = True


# ===== APPLICATIONS =====

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    "rest_framework",
    "voyages.apps.VoyagesConfig",
    "drf_yasg",
    "graphene_django",
    "corsheaders",
]

MIDDLEWARE = [
    "corsheaders.middleware.CorsMiddleware",
    'django.middleware.security.SecurityMiddleware',
    "whitenoise.middleware.WhiteNoiseMiddleware",             # sert le CSS de l'admin et de Swagger en ligne
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'travelhub.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'travelhub.wsgi.application'


# ===== BASE DE DONNÉES =====

if os.environ.get("DATABASE_URL"):                            # en ligne : base Supabase (adresse dans une variable)
    DATABASES = {
        "default": dj_database_url.parse(
            os.environ["DATABASE_URL"], conn_max_age=600, ssl_require=True
        )
    }
else:                                                         # sur le PC : ta base PostgreSQL locale (comme avant)
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.postgresql",
            "NAME": "travelhub",
            "USER": "travelhub_user",
            "PASSWORD": os.environ.get("DB_PASSWORD"),
            "HOST": "localhost",
            "PORT": "5432",
        }
    }


# ===== MOTS DE PASSE =====

AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]


# ===== LANGUE ET HEURE =====

LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'UTC'
USE_I18N = True
USE_TZ = True


# ===== FICHIERS STATIQUES (CSS, JS) =====

STATIC_URL = 'static/'
STATIC_ROOT = BASE_DIR / "staticfiles"                        # collectstatic range tout ici
STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {"BACKEND": "whitenoise.storage.CompressedManifestStaticFilesStorage"}, # compressés par whitenoise
}


# ===== COURRIEL =====

MAILERS = {
    'default': {
        'BACKEND': 'django.core.mail.backends.console.EmailBackend',
    },
}


# ===== API (REST, Swagger, JWT, GraphQL) =====

REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": [
        "rest_framework_simplejwt.authentication.JWTAuthentication",
    ],
}

SWAGGER_SETTINGS = {
    "SECURITY_DEFINITIONS": {
        "Bearer": {"type": "apiKey", "name": "Authorization", "in": "header"},
    },
    "USE_SESSION_AUTH": False,
}

SIMPLE_JWT = {
    "ACCESS_TOKEN_LIFETIME": timedelta(minutes=60),
}

GRAPHENE = {
    "SCHEMA": "voyages.schema.schema",
}


# ===== CORS : qui a le droit d'appeler l'API depuis un navigateur =====

CORS_ALLOWED_ORIGINS = [
    "http://localhost:3000",
    "http://127.0.0.1:3000",
]
FRONTEND_URL = os.environ.get("FRONTEND_URL")                 # ex. https://travelhub-frontend.vercel.app
if FRONTEND_URL:
    CORS_ALLOWED_ORIGINS.append(FRONTEND_URL)                 # on ajoute l'adresse Vercel