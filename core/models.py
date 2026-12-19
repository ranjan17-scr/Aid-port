from django.db import models
from django.contrib.auth.models import User
class Report(models.Model):
    pincode = models.CharField(max_length=6)
    lat = models.FloatField(); lon = models.FloatField()
    q = models.IntegerField(db_index=True); r = models.IntegerField(db_index=True)
    image = models.ImageField(upload_to="reports/")
    note = models.CharField(max_length=300, blank=True)
    loc_source = models.CharField(max_length=8, default="postal")
    accuracy = models.FloatField(null=True, blank=True)
    phone = models.CharField(max_length=10, blank=True, default="", db_index=True)
    device = models.CharField(max_length=32, blank=True, default="", db_index=True)
    people_count = models.PositiveIntegerField(null=True, blank=True)
    resolved = models.BooleanField(default=False)
    created = models.DateTimeField(auto_now_add=True)
    class Meta:
        ordering = ["-created"]
        constraints = [models.UniqueConstraint(fields=["phone"], condition=models.Q(resolved=False) & ~models.Q(phone=""), name="one_open_request_per_phone")]
class Officer(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    on_duty = models.BooleanField(default=False)
    def __str__(self): return self.user.get_full_name() or self.user.username
class Zone(models.Model):
    q = models.IntegerField(); r = models.IntegerField()
    state = models.CharField(max_length=60, blank=True); district = models.CharField(max_length=80, blank=True)
    code = models.CharField(max_length=20, unique=True)
    class Meta: unique_together = ("q", "r")
    @property
    def place(self): return ", ".join(x for x in (self.district, self.state) if x) or "Location unknown"
    def __str__(self): return self.code
class StoredFile(models.Model):
    name = models.CharField(max_length=200, unique=True)
    data = models.BinaryField()
