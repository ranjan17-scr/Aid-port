import sys
from django.core.management.base import BaseCommand
from core import vision
class Command(BaseCommand):
    help = "Diagnose why people counting is not working."
    def handle(self, *a, **k):
        w = self.stdout.write
        w(f"Python: {sys.executable} ({sys.version.split()[0]})")
        if vision.cv2 is None:
            w("RESULT: OpenCV is missing or the wrong version. Run:  python -m pip uninstall -y opencv-python-headless  then  python -m pip install \"opencv-python-headless<5\""); return
        w(f"OpenCV version: {vision.cv2.__version__}")
        w(f"Face file exists: {vision.CASCADE.exists()}  ({vision.CASCADE})")
        import numpy as np
        ok, buf = vision.cv2.imencode(".jpg", np.full((480, 640, 3), 128, np.uint8))
        r = vision.count_people(buf.tobytes())
        w("RESULT: working (blank test image counted %s)" % r if r is not None else "RESULT: OpenCV is installed but counting failed. See the error above.")
