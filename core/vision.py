"""People counting with OpenCV only (no model download): full-body HOG detector + frontal-face detector.
Count = the larger of the two, so both full-body scenes and close-up photos are handled."""
try:
    import cv2, numpy as np
    if not hasattr(cv2, "HOGDescriptor") or not hasattr(cv2, "CascadeClassifier"):
        print("WARNING: this OpenCV version lacks the detectors we need (OpenCV 5 removed them). Run: python -m pip install \"opencv-python-headless<5\"")
        cv2 = None
except ImportError:
    cv2 = None
    print("WARNING: OpenCV is not installed, so people in photos cannot be counted. Run: pip install opencv-python-headless")
from pathlib import Path
CASCADE = Path(__file__).parent / "assets" / "haarcascade_frontalface_default.xml"
_hog = _face = None
def count_people(raw: bytes):
    """Returns number of people detected, or None if detection is unavailable."""
    global _hog, _face
    if cv2 is None: return None
    try:
        if _hog is None:
            _hog = cv2.HOGDescriptor(); _hog.setSVMDetector(cv2.HOGDescriptor_getDefaultPeopleDetector())
            _face = cv2.CascadeClassifier(str(CASCADE))
            if _face.empty(): raise RuntimeError(f"Could not load face file: {CASCADE}")
        img = cv2.imdecode(np.frombuffer(raw, np.uint8), cv2.IMREAD_COLOR)
        if img is None: return None
        h, w = img.shape[:2]
        if w > 900: img = cv2.resize(img, (900, int(h*900/w)))
        bodies = 0
        rects, weights = _hog.detectMultiScale(img, winStride=(8, 8), padding=(8, 8), scale=1.05)
        if len(rects):
            boxes = [[int(x), int(y), int(a), int(b)] for x, y, a, b in rects]
            bodies = len(cv2.dnn.NMSBoxes(boxes, [float(x) for x in np.ravel(weights)], 0.5, 0.4))
        faces = len(_face.detectMultiScale(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY), scaleFactor=1.1, minNeighbors=6, minSize=(40, 40)))
        return max(bodies, faces)
    except Exception:
        import traceback; print("People counting failed:"); traceback.print_exc()
        return None
