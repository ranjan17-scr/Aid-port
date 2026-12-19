from django.core.files.base import ContentFile
from django.core.files.storage import Storage
from django.utils.deconstruct import deconstructible
@deconstructible
class DatabaseStorage(Storage):
    """Keeps uploaded photos in the database so they survive restarts on hosts with temporary disks."""
    def _m(self):
        from .models import StoredFile
        return StoredFile
    def _open(self, name, mode="rb"): return ContentFile(bytes(self._m().objects.get(name=name).data), name=name)
    def _save(self, name, content):
        self._m().objects.update_or_create(name=name, defaults={"data": content.read()}); return name
    def exists(self, name): return self._m().objects.filter(name=name).exists()
    def delete(self, name): self._m().objects.filter(name=name).delete()
    def size(self, name): return len(self._m().objects.get(name=name).data)
    def url(self, name): return "/media/" + name
