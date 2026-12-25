# Aid-port
Disaster incident clustering and hotspot detection system with live location tracking and face detection using OpenCV.\
A dual-interface web platform where affected citizens report disasters with live images and GPS location or Postal code, while NDRF teams receive a consolidated map view to monitor hotspots and deploy resources to the right zones instantly.

## Features :
- `New`: Reporting works offline after loading the site once, saves and queues the report on device and uploads it when connected.
- Displays the NDRF helpline number to report on call.
- Divides the map into hexagonal zones of about 11sq.km areas for accessibility.
- Scans number of people in a picture and adds them to report numbers, thus not everyone needs to have a smartphone with them.
- Checks the number of reports and people affected, and suggests the number of officers to send for rescue based on availability.
- Uses mobile number and cookies for one-report per phone, to avoid report number inflation.

## Run locally : 
-> pip install -r requirements.txt\
-> python manage.py migrate\
-> python manage.py runserver

For NDRF registration code, [Mail me](mailto:rashmird871@gmail.com)
