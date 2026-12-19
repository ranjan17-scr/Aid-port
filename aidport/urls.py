from django.urls import path, include, re_path
from django.conf import settings
from django.views.static import serve
from core.views import media
urlpatterns = [path("", include("core.urls"))]
urlpatterns += [re_path(r"^media/(?P<path>.+)$", media)] if settings.USE_DB_STORAGE else [re_path(r"^media/(?P<path>.+)$", serve, {"document_root": settings.MEDIA_ROOT})]
