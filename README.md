# aid-port
Disaster incident clustering and hotspot detection (Django).

Run locally: pip install -r requirements.txt, python manage.py migrate, python manage.py runserver
Deploy: push to GitHub, then Render > New > Blueprint (reads render.yaml). Set RPF_INVITE_CODE when asked.
Environment variables: SECRET_KEY, DEBUG (0 in production), RPF_INVITE_CODE, REF_LAT, HEX_AREA_KM2, DATABASE_URL.
