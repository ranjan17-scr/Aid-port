# Aid-port
Disaster incident clustering and hotspot detection system with live location tracking and face detection using OpenCV.\
A dual-interface web platform where affected citizens report disasters with live images and GPS location or Postal code, while NDRF teams receive a consolidated map view to monitor hotspots and deploy resources to the right zones instantly.


# Overview :
During disasters, network outages and duplicate or unverified reports slow down rescue dispatch. Aid-port solves this with a dual-interface web platform:
1. Citizen Reporting Portal: Works offline after the initial load, verifies incidents through live camera capture, estimates group size automatically using OpenCV, and queues reports locally until connectivity returns.
2. NDRF Responder Dashboard: Aggregates incoming reports into ~11 sq. km hexagonal zones to highlight high-density hotspots and recommend officer deployment based on affected headcount and team availability.

## Key Features :
- **Offline Report Queueing:** Caches the reporting interface on the device so citizens can capture photos, log locations, and save reports without an active internet connection; syncs automatically once back online.
- **Automated Headcount Estimation:** Scans captured live photos to detect the number of people visible, ensuring individuals without smartphones are still counted in rescue triage.
- **Anti-Spoofing:** Enforces live camera capture (blocking gallery uploads) alongside mobile number and cookie checks to limit submissions to one report per device.
- **Hexagonal Spatial Clustering:** Divides the map into ~11 sq. km hexagonal zones to group nearby incidents cleanly and avoid boundary distortion.
- **Resource Allocation:** Calculates total reports and estimated people affected per zone to suggest the number of rescue officers to deploy.
- **Instant Helpline Fallback:** Surfaces one-tap calling to the NDRF emergency helpline when data connectivity is unavailable.

## Run locally

**Requirements:** Python 3.10 or newer (3.12 recommended). No Git needed.

1. Download the project (green **Code** button, then **Download ZIP**), unzip it, and open a terminal in the folder that contains `manage.py`.
2. (Recommended) Create a virtual environment:
   - Windows: `python -m venv venv` then `venv\Scripts\activate`
   - Mac/Linux: `python3 -m venv venv` then `source venv/bin/activate`
3. Install the dependencies:
   ```
   pip install -r requirements.txt
   ```
4. Create the local database:
   ```
   python manage.py migrate
   ```
5. Start the server:
   ```
   python manage.py runserver
   ```
6. Open the site:
   - Help seeker page: http://127.0.0.1:8000/
   - NDRF officer sign-up: http://127.0.0.1:8000/ndrf/signup/ (default invite code: `NDRF2026`)
   - NDRF login and dashboard: http://127.0.0.1:8000/ndrf/login/

Press `Ctrl+C` in the terminal to stop the server.

### Notes
- The camera and GPS work on `localhost`. Testing from a phone needs HTTPS.
- Postal-code lookup and zone names (for example `KA-BEN-001`) use OpenStreetMap, so they need an internet connection.
- People counting uses OpenCV 4. Check it with `python manage.py checkcounter`, and count older reports with `python manage.py recount`.
- Locally, data is stored in `db.sqlite3` and photos in the `media/` folder. To reset everything, stop the server, delete both, and run `python manage.py migrate` again. The dashboard also has a **Clear data** button.
- Optional settings (environment variables): `NDRF_INVITE_CODE`, `REF_LAT` (latitude near your district) and `HEX_AREA_KM2` (zone size, default 11).
