from django.core.management.base import BaseCommand
from core.models import Report
from core.vision import count_people
class Command(BaseCommand):
    help = "Re-run people counting on reports that have no count yet (people_count is empty)."
    def handle(self, *a, **k):
        n = 0
        for r in Report.objects.filter(people_count__isnull=True):
            try:
                with r.image.open("rb") as f: c = count_people(f.read())
            except Exception: c = None
            if c is not None: r.people_count = c; r.save(); n += 1
        self.stdout.write(f"Updated {n} report(s).")
