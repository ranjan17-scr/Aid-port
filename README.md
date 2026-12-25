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

## Run locally : 
``` pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```
