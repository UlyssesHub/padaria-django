import os
from datetime import time
from decimal import Decimal
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent


SECRET_KEY = os.environ.get(
    "DJANGO_SECRET_KEY",
    "django-insecure-chave-apenas-para-desenvolvimento-troque-em-producao",
)

DEBUG = os.environ.get("DJANGO_DEBUG", "True") == "True"

ALLOWED_HOSTS = os.environ.get("DJANGO_ALLOWED_HOSTS", "localhost,127.0.0.1").split(",")


INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "django.contrib.humanize",
    "core",
    "catalogo",
    "carrinho",
    "pedidos",
    "contas",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "padaria.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                "core.context_processors.padaria",
                "carrinho.context_processors.carrinho",
            ],
        },
    },
]

WSGI_APPLICATION = "padaria.wsgi.application"


DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db.sqlite3",
    }
}


AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

LOGIN_URL = "contas:entrar"
LOGIN_REDIRECT_URL = "catalogo:lista"
LOGOUT_REDIRECT_URL = "core:home"


LANGUAGE_CODE = "pt-br"
TIME_ZONE = "America/Sao_Paulo"
USE_I18N = True
USE_TZ = True


STATIC_URL = "static/"
STATICFILES_DIRS = [BASE_DIR / "static"]
STATIC_ROOT = BASE_DIR / "staticfiles"

MEDIA_URL = "media/"
MEDIA_ROOT = BASE_DIR / "media"

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"


PADARIA = {
    "NOME": "Padaria Pão e Lar",
    "SLOGAN": "Pão quentinho, sem fila.",
    "TELEFONE": "(61) 3333-0000",
    "WHATSAPP": "(61) 99999-0000",
    "EMAIL": "contato@paoelar.com.br",
    "ENDERECO": "Quadra 101, Loja 12 — Asa Sul, Brasília/DF",
    "FUNCIONAMENTO": "Todos os dias, das 6h às 21h",
    "FORNADAS": ["6h", "9h", "12h", "16h", "18h30"],
    "PRIMEIRO_HORARIO": time(7, 0),
    "ULTIMO_HORARIO": time(20, 0),
    "INTERVALO_MINUTOS": 30,
    "PEDIDOS_POR_HORARIO": 8,
    "ANTECEDENCIA_MINUTOS": 30,
    "DIAS_AGENDAMENTO": 3,
    "TAXA_ENTREGA": Decimal("6.00"),
    "FRETE_GRATIS_A_PARTIR": Decimal("60.00"),
}
