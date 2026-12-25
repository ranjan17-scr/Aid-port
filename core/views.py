import json, math, base64, io
from uuid import uuid4
from django.core.files.base import ContentFile
from PIL import Image
from django.conf import settings
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.db import IntegrityError, transaction
from django.db.models import Count, Q
from pathlib import Path
from django.http import HttpResponse, JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST
from .models import Report, Officer, StoredFile
from . import hexgrid as hx
from .zones import zone_for
from .vision import count_people
from django.db.models import Sum, Value, IntegerField
from django.db.models.functions import Greatest, Coalesce

def live_photo(data):
    """Accept only a camera frame sent as a JPEG data URL (no file uploads)."""
    if not data.startswith("data:image/jpeg;base64,"): return None
    try:
        raw = base64.b64decode(data.split(",", 1)[1])
        if len(raw) > 4_000_000: return None
        Image.open(io.BytesIO(raw)).verify()
        return ContentFile(raw, name=uuid4().hex + ".jpg")
    except Exception: return None

def submit_report(request, p, device):
    """Shared by the normal form and the offline-queue API. Returns {"ok", "code", "error"}."""
    img = live_photo(p.get("image_data", "") or "")
    try: lat, lon = float(p["lat"]), float(p["lon"])
    except (KeyError, ValueError, TypeError): lat = lon = None
    pin = str(p.get("pincode", "")).strip(); phone = "".join(c for c in str(p.get("phone", "")) if c.isdigit())[-10:]
    if not (pin.isdigit() and len(pin) == 6) or len(phone) != 10 or lat is None or not img:
        return {"ok": False, "code": "invalid", "error": "Enter a valid postal code, a 10-digit mobile number, allow location, and capture a live photo."}
    if Report.objects.filter(resolved=False).filter(Q(phone=phone) | Q(device=device)).exists():
        return {"ok": False, "code": "duplicate", "error": "You already have an open request. Only one request per person is allowed until it is resolved."}
    q, r = hx.zone_of(lat, lon)
    src = p.get("src") if p.get("src") in ("gps", "postal") else "postal"
    raw = img.read(); img.seek(0); people = count_people(raw)
    try: acc = float(p.get("acc")) if src == "gps" else None
    except (ValueError, TypeError): acc = None
    try:
        with transaction.atomic():
            Report.objects.create(people_count=people, loc_source=src, accuracy=acc, phone=phone, device=device, pincode=pin, lat=lat, lon=lon, q=q, r=r, image=img, note=str(p.get("note", ""))[:300])
    except IntegrityError:
        return {"ok": False, "code": "duplicate", "error": "You already have an open request."}
    messages.success(request, f"Request received for zone {zone_for(q, r, lat, lon).code}." + (f" {people} people detected in your photo." if people else "") + " Help is being coordinated.")
    return {"ok": True}

def seek(request):
    device = request.COOKIES.get("aid_device") or uuid4().hex
    done = False
    if request.method == "POST":
        res = submit_report(request, request.POST, device)
        if res["ok"]: done = True
        else: messages.error(request, res["error"])
    if done: resp = redirect("seek")
    else:
        ex = Report.objects.filter(resolved=False, device=device).first()
        resp = render(request, "core/seek.html", {"existing": ex, "zone": zone_for(ex.q, ex.r).code if ex else ""})
    resp.set_cookie("aid_device", device, max_age=31536000, samesite="Lax")
    return resp

@csrf_exempt  # anonymous public submission; also called by the service worker in the background
@require_POST
def api_report(request):
    try: p = json.loads(request.body or b"{}")
    except ValueError: p = None
    if not isinstance(p, dict): return JsonResponse({"ok": False, "code": "invalid", "error": "Bad request."}, status=400)
    device = request.COOKIES.get("aid_device") or uuid4().hex
    res = submit_report(request, p, device)
    resp = JsonResponse(res, status=200 if res["ok"] else (409 if res["code"] == "duplicate" else 400))
    resp.set_cookie("aid_device", device, max_age=31536000, samesite="Lax")
    return resp

def service_worker(request):
    js = (Path(__file__).parent / "assets" / "sw.js").read_text(encoding="utf-8")
    resp = HttpResponse(js, content_type="application/javascript"); resp["Cache-Control"] = "no-cache"; resp["Service-Worker-Allowed"] = "/"
    return resp

def allocate(n, counts):
    """Largest-remainder split of n officers across zones, proportional to open reports."""
    total = sum(counts)
    if not n or not total: return [0]*len(counts)
    raw = [n*c/total for c in counts]; out = [math.floor(x) for x in raw]
    for i in sorted(range(len(raw)), key=lambda i: (raw[i]-out[i], counts[i]), reverse=True)[:n-sum(out)]: out[i] += 1
    return out

def signup(request):
    form = UserCreationForm(request.POST or None)
    if request.method == "POST":
        if request.POST.get("code") != settings.NDRF_INVITE_CODE: messages.error(request, "Invalid NDRF invite code.")
        elif form.is_valid():
            u = form.save(); Officer.objects.create(user=u); login(request, u); return redirect("dashboard")
    return render(request, "core/signup.html", {"form": form})

@login_required
def dashboard(request):
    off, _ = Officer.objects.get_or_create(user=request.user)
    rows = list(Report.objects.filter(resolved=False).values("q","r").annotate(n=Count("id"), score=Sum(Greatest(Value(1), Coalesce("people_count", Value(0)), output_field=IntegerField()), output_field=IntegerField())).order_by("-score", "-n"))
    duty = Officer.objects.filter(on_duty=True).count()
    alloc = allocate(duty, [x["score"] for x in rows])
    zones = []
    for x, a in zip(rows, alloc):
        imgs = Report.objects.filter(resolved=False, q=x["q"], r=x["r"])[:3]
        la, lo = hx.center(x["q"], x["r"]); zo = zone_for(x["q"], x["r"])
        zones.append({"q":x["q"],"r":x["r"],"label":zo.code,"place":zo.place,"n":x["n"],"people":x["score"],"officers":a,"imgs":imgs,"poly":hx.polygon(x["q"],x["r"]),"c":[la,lo]})
    mapdata = [{k:z[k] for k in ("label","n","people","officers","poly","q","r")} for z in zones]
    return render(request, "core/dashboard.html", {"zones":zones,"duty":duty,"off":off,"mapdata":mapdata,
        "total":sum(z["n"] for z in zones),"people":sum(z["people"] for z in zones),"roster":Officer.objects.filter(on_duty=True)})

@login_required
@require_POST
def toggle_duty(request):
    o, _ = Officer.objects.get_or_create(user=request.user); o.on_duty = not o.on_duty; o.save()
    return redirect("dashboard")

@login_required
def zone(request, q, r):
    reps = Report.objects.filter(q=q, r=r); zo = zone_for(q, r)
    return render(request, "core/zone.html", {"reps":reps,"label":zo.code,"place":zo.place,"poly":json.dumps(hx.polygon(q,r))})

@login_required
@require_POST
def resolve(request, pk):
    rep = get_object_or_404(Report, pk=pk); rep.resolved = True; rep.save()
    return redirect("zone", q=rep.q, r=rep.r)

@login_required
@require_POST
def set_people(request, pk):
    rep = get_object_or_404(Report, pk=pk)
    try: rep.people_count = max(0, min(500, int(request.POST.get("n", "")))); rep.save()
    except ValueError: pass
    return redirect("zone", q=rep.q, r=rep.r)

def media(request, path):
    f = get_object_or_404(StoredFile, name=path)
    resp = HttpResponse(bytes(f.data), content_type="image/jpeg"); resp["Cache-Control"] = "private, max-age=86400"
    return resp
