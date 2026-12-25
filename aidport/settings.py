import os
from pathlib import Path
import dj_database_url
BASE_DIR = Path(__file__).resolve().parent.parent
ENV = os.environ
SECRET_KEY = ENV.get("SECRET_KEY", "dev-only-insecure-key")
DEBUG = ENV.get("DEBUG", "1") == "1"            # Render sets DEBUG=0
RENDER_HOST = ENV.get("RENDER_EXTERNAL_HOSTNAME")
ALLOWED_HOSTS = ["*"] if DEBUG else [h for h in [RENDER_HOST, *ENV.get("ALLOWED_HOSTS", "").split(",")] if h]
CSRF_TRUSTED_ORIGINS = [f"https://{RENDER_HOST}"] if RENDER_HOST else []
INSTALLED_APPS = ["django.contrib.auth","django.contrib.contenttypes","django.contrib.sessions","django.contrib.messages","core"]
MIDDLEWARE = ["django.contrib.sessions.middleware.SessionMiddleware","django.middleware.common.CommonMiddleware","django.middleware.csrf.CsrfViewMiddleware","django.contrib.auth.middleware.AuthenticationMiddleware","django.contrib.messages.middleware.MessageMiddleware"]
ROOT_URLCONF = "aidport.urls"
WSGI_APPLICATION = "aidport.wsgi.application"
TEMPLATES = [{"BACKEND":"django.template.backends.django.DjangoTemplates","APP_DIRS":True,"OPTIONS":{"context_processors":["django.template.context_processors.request","django.contrib.auth.context_processors.auth","django.contrib.messages.context_processors.messages"]}}]
# Database: PostgreSQL on Render (DATABASE_URL), SQLite on your computer.
DATABASES = {"default": dj_database_url.config(default=f"sqlite:///{BASE_DIR / 'db.sqlite3'}", conn_max_age=600)}
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
# Photos: stored in the database when deployed (hosts wipe local disks), in /media locally.
USE_DB_STORAGE = bool(ENV.get("DATABASE_URL"))
STORAGES = {"default": {"BACKEND": "core.storage.DatabaseStorage" if USE_DB_STORAGE else "django.core.files.storage.FileSystemStorage"},
            "staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"}}
MEDIA_URL = "/media/"; MEDIA_ROOT = BASE_DIR / "media"
LOGIN_URL = "/ndrf/login/"; LOGIN_REDIRECT_URL = "/ndrf/"
USE_TZ = True; TIME_ZONE = "Asia/Kolkata"
if not DEBUG:
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
    SESSION_COOKIE_SECURE = CSRF_COOKIE_SECURE = True
# --- Aid-port config ---
HEX_AREA_KM2 = float(ENV.get("HEX_AREA_KM2", 11))   # target zone area (10-12 sq km)
REF_LAT = float(ENV.get("REF_LAT", 13.0))           # reference latitude, set near your district
NDRF_INVITE_CODE = ENV.get("NDRF_INVITE_CODE") or ENV.get("RPF_INVITE_CODE", "NDRF2026")  # old RPF_INVITE_CODE name still works
