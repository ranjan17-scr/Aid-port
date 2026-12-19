"""Pointy-top hex grid (axial q,r) over a flat projection. Independent of postal boundaries."""
import math
from django.conf import settings
S = math.sqrt(settings.HEX_AREA_KM2 / (3*math.sqrt(3)/2))   # hex side length in km
KX = 111.32*math.cos(math.radians(settings.REF_LAT)); KY = 110.57
def _xy(lat, lon): return lon*KX, lat*KY
def zone_of(lat, lon):
    x, y = _xy(lat, lon)
    q = (math.sqrt(3)/3*x - y/3)/S; r = (2/3*y)/S
    cx, cz, cy = q, r, -q-r
    rx, ry, rz = round(cx), round(cy), round(cz)
    dx, dy, dz = abs(rx-cx), abs(ry-cy), abs(rz-cz)
    if dx > dy and dx > dz: rx = -ry-rz
    elif dy > dz: ry = -rx-rz
    else: rz = -rx-ry
    return rx, rz
def center(q, r):
    x = S*math.sqrt(3)*(q + r/2); y = S*1.5*r
    return y/KY, x/KX
def polygon(q, r):
    la, lo = center(q, r)
    return [[la + S*math.sin(math.radians(60*i+30))/KY, lo + S*math.cos(math.radians(60*i+30))/KX] for i in range(6)]
def label(q, r): return f"Z{q}.{r}"
