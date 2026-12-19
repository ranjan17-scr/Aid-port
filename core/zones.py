"""Readable zone names: <STATE>-<DISTRICT>-<NNN>, e.g. KA-BEN-004 (Karnataka, Bengaluru, 4th zone)."""
import json, re, urllib.request
from django.db import IntegrityError, transaction
from . import hexgrid as hx
from .models import Zone
STATES = {"andhra pradesh":"AP","arunachal pradesh":"AR","assam":"AS","bihar":"BR","chhattisgarh":"CG","goa":"GA","gujarat":"GJ","haryana":"HR","himachal pradesh":"HP","jharkhand":"JH","karnataka":"KA","kerala":"KL","madhya pradesh":"MP","maharashtra":"MH","manipur":"MN","meghalaya":"ML","mizoram":"MZ","nagaland":"NL","odisha":"OD","punjab":"PB","rajasthan":"RJ","sikkim":"SK","tamil nadu":"TN","telangana":"TS","tripura":"TR","uttar pradesh":"UP","uttarakhand":"UK","west bengal":"WB","delhi":"DL","jammu and kashmir":"JK","ladakh":"LA","puducherry":"PY","chandigarh":"CH"}
def _reverse(lat, lon):
    try:
        req = urllib.request.Request(f"https://nominatim.openstreetmap.org/reverse?format=jsonv2&zoom=10&addressdetails=1&lat={lat}&lon={lon}", headers={"User-Agent": "aid-port/1.0"})
        a = json.load(urllib.request.urlopen(req, timeout=5)).get("address", {})
    except Exception: return "", ""
    return a.get("state", ""), a.get("state_district") or a.get("county") or a.get("city") or a.get("region", "")
def _letters(s): return re.sub(r"[^A-Za-z]", "", re.sub(r"(?i)\bdistrict\b", "", s)).upper()
def zone_for(q, r, lat=None, lon=None):
    z = Zone.objects.filter(q=q, r=r).first()
    if z: return z
    if lat is None: lat, lon = hx.center(q, r)
    state, dist = _reverse(lat, lon)
    sc = STATES.get(state.lower()) or _letters(state)[:2] or "XX"
    L = _letters(dist) or "XXX"
    taken = set(Zone.objects.filter(state=state).exclude(district=dist).values_list("code", flat=True))
    taken = {c.split("-")[1] for c in taken}
    dc = next((c for c in [L[:3]] + [L[:2] + ch for ch in L[3:]] if c not in taken), L[:3] + "2")
    seq = Zone.objects.filter(state=state, district=dist).count() + 1
    try:
        with transaction.atomic():
            return Zone.objects.create(q=q, r=r, state=state, district=dist, code=f"{sc}-{dc}-{seq:03d}")
    except IntegrityError:
        return Zone.objects.filter(q=q, r=r).first() or Zone.objects.create(q=q, r=r, state=state, district=dist, code=f"{sc}-{dc}-{seq:03d}-{q}{r}")
