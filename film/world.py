"""Infographic layer: flags, maps, globe, routes, passport stamps, progress bar, labels, journal."""
import json, math, os, functools
import numpy as np
import skia
from .gfx import (ROOT, W, H, C, mix, darker, lighter, catmull, poly, ellipse, rrect, union, inter, diff, fill,
                  stroke, cel, flat, lin_grad, rad_grad, grad_paint, blurred, draw_text, font, textured,
                  noise_paint, ease, ease_out_back, LINE)

GEO = os.path.join(ROOT, "assets", "geo")
REF = os.path.join(ROOT, "refferences")

# ------------------------------------------------------------------ flags (facts.md)
FLAG_RATIO = {"RO": 2 / 3, "GH": 2 / 3, "EC": 2 / 3, "BE": 13 / 15}


@functools.lru_cache(None)
def ecuador_arms():
    """Coat of arms cut from the official flag image in refferences/ (public domain)."""
    img = skia.Image.open(os.path.join(REF, "maps-flags", "ecuador flag.png"))
    return img


def flag_surface(code, w):
    h = int(round(w * FLAG_RATIO[code]))
    s = skia.Surface(int(w), h)
    c = s.getCanvas()
    if code == "RO":
        for i, col in enumerate(("#002B7F", "#FCD116", "#CE1126")):
            c.drawRect(skia.Rect(i * w / 3, 0, (i + 1) * w / 3 + 1, h), fill(col))
    elif code == "BE":
        for i, col in enumerate(("#000000", "#FDDA24", "#EF3340")):
            c.drawRect(skia.Rect(i * w / 3, 0, (i + 1) * w / 3 + 1, h), fill(col))
    elif code == "GH":
        for i, col in enumerate(("#CE1126", "#FCD116", "#006B3F")):
            c.drawRect(skia.Rect(0, i * h / 3, w, (i + 1) * h / 3 + 1), fill(col))
        cx, cy, r = w / 2, h / 2, h / 6 * 0.95
        pts = []
        for k in range(10):
            a = -math.pi / 2 + k * math.pi / 5
            rr = r if k % 2 == 0 else r * 0.382
            pts.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr))
        c.drawPath(poly(pts), fill("#000000"))
    elif code == "EC":
        # official flag (refferences/maps-flags, public domain): yellow 2/4, blue 1/4, red 1/4 + coat of arms
        c.drawImageRect(ecuador_arms(), skia.Rect(0, 0, 960, 640), skia.Rect(0, 0, w, h),
                        skia.SamplingOptions(skia.FilterMode.kLinear))
    return s.makeImageSnapshot()


def draw_flag(canvas, code, x, y, w, t=0.0, wave=1.0, pole=True, pole_h=None, shadow=True):
    """Waving flag on a pole. (x, y) = top of the pole attachment. t = time in seconds."""
    img = flag_surface(code, 400)
    fw, fh = img.width(), img.height()
    h = w * FLAG_RATIO[code]
    if pole:
        ph = pole_h or h * 3.2
        canvas.drawRoundRect(skia.Rect(x - 5, y - 14, x + 5, y + ph), 4, 4, fill("#8a8f96"))
        canvas.drawRoundRect(skia.Rect(x - 5, y - 14, x + 5, y + ph), 4, 4, stroke(LINE, 2))
        canvas.drawCircle(x, y - 16, 8, fill("#d9b44a"))
        canvas.drawCircle(x, y - 16, 8, stroke(LINE, 2))
    # mesh warp in vertical strips
    n = 24
    for i in range(n):
        u0, u1 = i / n, (i + 1) / n
        def off(u):
            return wave * u * h * 0.07 * math.sin(u * 5.5 - t * 4.2)
        def shade(u):
            return 1.0 + 0.18 * wave * u * math.cos(u * 5.5 - t * 4.2)
        x0, x1 = x + u0 * w, x + u1 * w + 0.8
        y0, y1 = y + off(u0), y + off(u1)
        src = skia.Rect(u0 * fw, 0, u1 * fw, fh)
        # quad approximated by drawing the strip with a skew
        m = skia.Matrix()
        m.setPolyToPoly([skia.Point(0, 0), skia.Point(1, 0), skia.Point(0, 1)],
                        [skia.Point(x0, y0), skia.Point(x1, y1), skia.Point(x0, y0 + h)])
        canvas.save()
        canvas.concat(m)
        canvas.drawImageRect(img, src, skia.Rect(0, 0, 1, 1), skia.SamplingOptions(skia.FilterMode.kLinear))
        sh = shade((u0 + u1) / 2)
        if sh < 1:
            canvas.drawRect(skia.Rect(0, 0, 1, 1), fill("#000000", int((1 - sh) * 255 * 0.9)))
        else:
            p = fill("#ffffff", int((sh - 1) * 255 * 0.8))
            canvas.drawRect(skia.Rect(0, 0, 1, 1), p)
        canvas.restore()
    # outline
    top = [(x + u * w, y + wave * u * h * 0.07 * math.sin(u * 5.5 - t * 4.2)) for u in np.linspace(0, 1, 20)]
    bot = [(px, py + h) for px, py in reversed(top)]
    canvas.drawPath(poly(top + bot), stroke(darker("#555555", 0.4), 2))


# ------------------------------------------------------------------ geography
def equal_earth(lon, lat):
    A1, A2, A3, A4 = 1.340264, -0.081106, 0.000893, 0.003796
    lam, phi = np.radians(lon), np.radians(lat)
    th = np.arcsin(np.sqrt(3) / 2 * np.sin(phi))
    x = 2 * np.sqrt(3) * lam * np.cos(th) / (3 * (9 * A4 * th ** 8 + 7 * A3 * th ** 6 + 3 * A2 * th ** 2 + A1))
    y = A4 * th ** 9 + A3 * th ** 7 + A2 * th ** 3 + A1 * th
    return x, y


@functools.lru_cache(None)
def land_polys(res="110m"):
    d = json.load(open(os.path.join(GEO, f"ne_{res}_land.geojson"), encoding="utf-8"))
    out = []
    for f in d["features"]:
        g = f["geometry"]
        polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
        for pl in polys:
            out.append(np.array(pl[0]))
    return out


@functools.lru_cache(None)
def country_polys(iso):
    d = json.load(open(os.path.join(GEO, "ne_50m_admin_0_countries.geojson"), encoding="utf-8"))
    for f in d["features"]:
        p = f["properties"]
        if p.get("ISO_A3") == iso or p.get("ADM0_A3") == iso:
            g = f["geometry"]
            polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
            return [np.array(pl[0]) for pl in polys]
    return []


class WorldMap:
    """Paper world map in Equal Earth projection, with a 2D camera (center lon/lat + zoom)."""

    def __init__(self, x, y, w, h):
        self.box = (x, y, w, h)
        self.scale = w / 5.6   # full world width ~ 5.4 units

    def proj(self, lon, lat, cam):
        clon, clat, zoom = cam
        X, Y = equal_earth(np.asarray(lon, float), np.asarray(lat, float))
        cx, cy = equal_earth(clon, clat)
        x0, y0, w, h = self.box
        s = self.scale * zoom
        return x0 + w / 2 + (X - cx) * s, y0 + h / 2 - (Y - cy) * s

    def path_of(self, ring, cam):
        xs, ys = self.proj(ring[:, 0], ring[:, 1], cam)
        return poly(list(zip(xs.tolist(), ys.tolist())))

    def draw(self, canvas, cam, highlight=(), labels=True, tropics=0.0, equator=1.0, t=0.0, label_list=None):
        x0, y0, w, h = self.box
        canvas.save()
        canvas.clipRect(skia.Rect(x0, y0, x0 + w, y0 + h), doAntiAlias=True)
        # ocean
        canvas.drawRect(skia.Rect(x0, y0, x0 + w, y0 + h),
                        grad_paint(lin_grad((x0, y0), (x0, y0 + h), ["#9fd0d6", "#7cbcc8"])))
        canvas.drawPaint(noise_paint(0.004, 3, 11, 0.18, blend=skia.BlendMode.kOverlay))
        # graticule
        for lat in range(-60, 90, 30):
            xs, ys = self.proj(np.linspace(-180, 180, 90), np.full(90, lat), cam)
            canvas.drawPath(poly(list(zip(xs, ys)), closed=False), stroke("#ffffff", 1.2, 70))
        for lon in range(-180, 181, 30):
            xs, ys = self.proj(np.full(60, lon), np.linspace(-85, 85, 60), cam)
            canvas.drawPath(poly(list(zip(xs, ys)), closed=False), stroke("#ffffff", 1.2, 70))
        # tropical zone band
        if tropics > 0:
            top = list(zip(*self.proj(np.linspace(-180, 180, 90), np.full(90, 23.44), cam)))
            bot = list(zip(*self.proj(np.linspace(180, -180, 90), np.full(90, -23.44), cam)))
            band = poly(top + bot)
            canvas.drawPath(band, fill("#ffb347", int(95 * tropics)))
            for edge in (top, bot):
                canvas.drawPath(poly(edge, closed=False), stroke("#e07b1f", 2.5, int(200 * tropics)))
        # land
        land = skia.Path()
        for ring in land_polys():
            land.addPath(self.path_of(ring, cam))
        canvas.drawPath(shifted_path(land, 0, 5), blurred("#2d5560", 6, 90))
        canvas.drawPath(land, fill("#efdcae"))
        canvas.save()
        canvas.clipPath(land, doAntiAlias=True)
        canvas.drawPaint(noise_paint(0.012, 3, 5, 0.35, blend=skia.BlendMode.kMultiply))
        canvas.restore()
        canvas.drawPath(land, stroke("#8a6a43", 2.2))
        for iso, col, a in highlight:
            p = skia.Path()
            for ring in country_polys(iso):
                p.addPath(self.path_of(ring, cam))
            canvas.drawPath(p, fill(col, int(255 * a)))
            canvas.drawPath(p, stroke(darker(col, 0.4), 2.2, int(255 * a)))
        # equator
        if equator > 0:
            xs, ys = self.proj(np.linspace(-180, 180, 120), np.zeros(120), cam)
            pe = poly(list(zip(xs, ys)), closed=False)
            p = stroke("#d33a2c", 4, int(255 * equator))
            p.setPathEffect(skia.DashPathEffect.Make([18, 10], -t * 40))
            canvas.drawPath(pe, p)
        canvas.restore()
        # frame
        canvas.drawRoundRect(skia.Rect(x0, y0, x0 + w, y0 + h), 6, 6, stroke("#6b4a2b", 6))

    def route(self, canvas, pts, cam, progress, color="#c0392b", ship=False, t=0.0, dash=True):
        """animated dotted route through lon/lat waypoints; returns the head position"""
        lon = np.array([p[0] for p in pts], float)
        lat = np.array([p[1] for p in pts], float)
        # densify along great-circle-ish straight lines in lon/lat
        L, A = [], []
        for i in range(len(pts) - 1):
            for k in range(20):
                f = k / 20
                L.append(lon[i] + (lon[i + 1] - lon[i]) * f)
                A.append(lat[i] + (lat[i + 1] - lat[i]) * f)
        L.append(lon[-1]); A.append(lat[-1])
        xs, ys = self.proj(np.array(L), np.array(A), cam)
        P = list(zip(xs.tolist(), ys.tolist()))
        # smooth
        path = catmull(P, closed=False, tension=0.5) if len(P) > 2 else poly(P, closed=False)
        meas = skia.PathMeasure(path, False)
        total = meas.getLength()
        seg = skia.Path()
        meas.getSegment(0, total * max(0.0, min(1.0, progress)), seg, True)
        p = stroke(color, 6)
        if dash:
            p.setPathEffect(skia.DashPathEffect.Make([2, 14], 0))
            p.setStrokeWidth(7)
        canvas.drawPath(seg, stroke("#ffffff", 11, 160) if not dash else stroke("#ffffff", 0.1, 0))
        canvas.drawPath(seg, p)
        pos, tan = meas.getPosTan(total * max(0.0, min(1.0, progress)))
        return (pos.x(), pos.y()), (tan.x(), tan.y())


def shifted_path(p, dx, dy):
    q = skia.Path(p)
    q.offset(dx, dy)
    return q


# ------------------------------------------------------------------ globe (orthographic)
def ortho(lon, lat, lon0, lat0):
    lam, phi = np.radians(lon), np.radians(lat)
    l0, p0 = np.radians(lon0), np.radians(lat0)
    x = np.cos(phi) * np.sin(lam - l0)
    y = np.cos(p0) * np.sin(phi) - np.sin(p0) * np.cos(phi) * np.cos(lam - l0)
    vis = np.sin(p0) * np.sin(phi) + np.cos(p0) * np.cos(phi) * np.cos(lam - l0)
    return x, y, vis


def draw_globe(canvas, cx, cy, r, lon0, lat0=15, equator=1.0, tropics=0.0, highlight=(), t=0.0,
               stand=True, hemis=0.0):
    if stand:
        # wooden stand + meridian ring
        canvas.drawPath(poly([(cx - r * 0.45, cy + r * 1.45), (cx + r * 0.45, cy + r * 1.45),
                              (cx + r * 0.3, cy + r * 1.3), (cx - r * 0.3, cy + r * 1.3)]), fill("#7a4a26"))
        canvas.drawRect(skia.Rect(cx - 6, cy + r, cx + 6, cy + r * 1.32), fill("#8d5a30"))
    canvas.drawCircle(cx, cy, r, fill("#5aa7c4"))
    canvas.drawCircle(cx, cy, r, grad_paint(rad_grad((cx - r * 0.35, cy - r * 0.4), r * 1.3,
                                                     ["#bfe9f2", "#5aa7c4", "#2e6f8e"], [0, 0.55, 1])))
    sphere = ellipse(cx, cy, r, r)
    canvas.save()
    canvas.clipPath(sphere, doAntiAlias=True)

    def ring_path(ring):
        x, y, v = ortho(ring[:, 0], ring[:, 1], lon0, lat0)
        # push hidden points to the horizon
        n = np.sqrt(x * x + y * y) + 1e-9
        x = np.where(v < 0, x / n, x)
        y = np.where(v < 0, y / n, y)
        if (v < 0).all():
            return None
        return poly(list(zip((cx + x * r).tolist(), (cy - y * r).tolist())))

    if hemis > 0:  # northern / southern hemisphere tint
        top = skia.Path()
        xs, ys, v = ortho(np.linspace(-180, 180, 181), np.zeros(181), lon0, lat0)
        canvas.drawRect(skia.Rect(cx - r, cy - r, cx + r, cy + r), fill("#ffffff", 0))
    land = skia.Path()
    for ring in land_polys():
        p = ring_path(ring)
        if p is not None:
            land.addPath(p)
    canvas.drawPath(land, fill("#e9d39c"))
    canvas.drawPath(land, grad_paint(rad_grad((cx - r * 0.35, cy - r * 0.4), r * 1.3,
                                             ["#fff4d0", "#e2c98a", "#9c8150"], [0, 0.5, 1]), 180))
    for iso, col, a in highlight:
        p = skia.Path()
        for ring in country_polys(iso):
            q = ring_path(ring)
            if q is not None:
                p.addPath(q)
        canvas.drawPath(p, fill(col, int(255 * a)))
    canvas.drawPath(land, stroke("#6b5434", 1.6))
    if tropics > 0:
        for lat in (23.44, -23.44):
            lons = np.linspace(-180, 180, 181)
            x, y, v = ortho(lons, np.full(181, lat), lon0, lat0)
            pts = [(cx + a * r, cy - b * r) for a, b, vv in zip(x, y, v) if vv > 0]
            if len(pts) > 2:
                canvas.drawPath(poly(pts, closed=False), stroke("#e07b1f", 3, int(220 * tropics)))
        # band fill
        band = skia.Path()
        lons = np.linspace(-180, 180, 181)
        xa, ya, va = ortho(lons, np.full(181, 23.44), lon0, lat0)
        xb, yb, vb = ortho(lons[::-1], np.full(181, -23.44), lon0, lat0)
        pa = [(cx + a * r, cy - b * r) for a, b, vv in zip(xa, ya, va) if vv > 0]
        pb = [(cx + a * r, cy - b * r) for a, b, vv in zip(xb, yb, vb) if vv > 0]
        if len(pa) > 2 and len(pb) > 2:
            canvas.drawPath(poly(pa + pb), fill("#ffb347", int(80 * tropics)))
    if equator > 0:
        lons = np.linspace(-180, 180, 241)
        x, y, v = ortho(lons, np.zeros(241), lon0, lat0)
        pts = [(cx + a * r, cy - b * r) for a, b, vv in zip(x, y, v) if vv > 0]
        if len(pts) > 2:
            pth = poly(pts, closed=False)
            canvas.drawPath(pth, stroke("#ffffff", 8, int(140 * equator)))
            p = stroke("#d33a2c", 5, int(255 * equator))
            p.setPathEffect(skia.DashPathEffect.Make([16, 9], -t * 30))
            canvas.drawPath(pth, p)
    # specular + terminator shading
    canvas.drawCircle(cx, cy, r, grad_paint(rad_grad((cx + r * 0.5, cy + r * 0.5), r * 1.6,
                                                     [C("#000000", 0), C("#0b1d2a", 110)], [0.45, 1])))
    canvas.drawOval(skia.Rect(cx - r * 0.62, cy - r * 0.75, cx - r * 0.05, cy - r * 0.35), blurred("#ffffff", r * 0.08, 70))
    canvas.restore()
    canvas.drawCircle(cx, cy, r, stroke(LINE, 3.5))
    if stand:
        canvas.drawArc(skia.Rect(cx - r * 1.12, cy - r * 1.12, cx + r * 1.12, cy + r * 1.12), 100, 250, False,
                       stroke("#b8892f", 7))
        canvas.drawArc(skia.Rect(cx - r * 1.12, cy - r * 1.12, cx + r * 1.12, cy + r * 1.12), 100, 250, False,
                       stroke(LINE, 1.5))


def globe_point(cx, cy, r, lon, lat, lon0, lat0):
    x, y, v = ortho(np.array([lon]), np.array([lat]), lon0, lat0)
    return cx + x[0] * r, cy - y[0] * r, v[0]


# ------------------------------------------------------------------ labels & UI
def label_pill(canvas, text, x, y, size=44, color="#5a3320", bg="#fff8ea", appear=1.0, pointer=None,
               border="#c8873f", align="center"):
    """Romanian label that pops in (appear 0..1). pointer=(px,py) draws a leader line."""
    if appear <= 0:
        return
    k = ease_out_back(min(1.0, appear * 1.0))
    f = font(size, "Baloo2", 700)
    tw = f.measureText(text)
    pw, ph = tw + size * 0.9, size * 1.35
    if align == "left":
        x = x + pw / 2
    canvas.save()
    canvas.translate(x, y)
    canvas.scale(k, k)
    if pointer is not None:
        px, py = pointer[0] - x, pointer[1] - y
        canvas.drawLine(0, 0, px / k, py / k, stroke(border, 4))
        canvas.drawCircle(px / k, py / k, 8, fill(border))
        canvas.drawCircle(px / k, py / k, 8, stroke("#ffffff", 3))
    r = skia.RRect.MakeRectXY(skia.Rect(-pw / 2, -ph / 2, pw / 2, ph / 2), ph / 2, ph / 2)
    canvas.drawRRect(r, blurred("#000000", 6, 70))
    canvas.drawRRect(r, fill(bg))
    canvas.drawRRect(r, stroke(border, 4))
    draw_text(canvas, text, 0, size * 0.35, size, color, weight=700)
    canvas.restore()


def arrow(canvas, x0, y0, x1, y1, color="#c8873f", w=10, progress=1.0, bend=0.0):
    progress = max(0.0, min(1.0, progress))
    if progress <= 0:
        return
    mx, my = (x0 + x1) / 2 - (y1 - y0) * bend, (y0 + y1) / 2 + (x1 - x0) * bend
    p = skia.Path()
    p.moveTo(x0, y0)
    p.quadTo(mx, my, x1, y1)
    meas = skia.PathMeasure(p, False)
    L = meas.getLength()
    seg = skia.Path()
    meas.getSegment(0, L * progress, seg, True)
    canvas.drawPath(seg, stroke("#ffffff", w + 6, 200))
    canvas.drawPath(seg, stroke(color, w))
    pos, tan = meas.getPosTan(L * progress)
    ang = math.atan2(tan.y(), tan.x())
    hx, hy = pos.x(), pos.y()
    s = w * 2.4
    head = poly([(hx + math.cos(ang) * s, hy + math.sin(ang) * s),
                 (hx + math.cos(ang + 2.4) * s, hy + math.sin(ang + 2.4) * s),
                 (hx + math.cos(ang - 2.4) * s, hy + math.sin(ang - 2.4) * s)])
    canvas.drawPath(head, fill(color))
    canvas.drawPath(head, stroke("#ffffff", 3))


def step_badge(canvas, n, x, y, r=34, color="#8a4b22", appear=1.0):
    if appear <= 0:
        return
    k = ease_out_back(appear)
    canvas.save()
    canvas.translate(x, y)
    canvas.scale(k, k)
    canvas.drawCircle(0, 3, r, blurred("#000000", 4, 80))
    canvas.drawCircle(0, 0, r, fill(color))
    canvas.drawCircle(0, 0, r, stroke("#fff3dc", 4))
    draw_text(canvas, str(n), 0, r * 0.42, r * 1.25, "#fff3dc", weight=800)
    canvas.restore()


STAGES = ["Recoltare", "Fermentare", "Uscare", "Transport", "Curățare", "Prăjire", "Măcinare", "Amestecare",
          "Rafinare", "Conșare", "Temperare", "Turnare", "Răcire", "Ambalare"]
STAGE_ICONS = ["pod", "leaf", "sun", "ship", "brush", "fire", "mill", "mix", "roll", "spoon", "thermo", "mold",
               "snow", "box"]


def progress_bar(canvas, active, x=360, y=40, w=1200, done_frac=1.0, highlight_pulse=0.0, alpha=1.0):
    """Process progress bar across the top: 14 stages, Romanian names, active stage highlighted."""
    n = len(STAGES)
    h = 56
    canvas.saveLayerAlpha(None, int(255 * alpha))
    r = skia.RRect.MakeRectXY(skia.Rect(x, y, x + w, y + h), h / 2, h / 2)
    canvas.drawRRect(r, blurred("#000000", 6, 70))
    canvas.drawRRect(r, fill("#3b2216", 235))
    step = (w - 60) / (n - 1)
    for i in range(n):
        cx = x + 30 + i * step
        cy = y + 26
        if i < n - 1:
            col = "#e3a24a" if i < active else "#6d4a35"
            canvas.drawLine(cx, cy, cx + step, cy, stroke(col, 5))
    for i in range(n):
        cx = x + 30 + i * step
        cy = y + 26
        if i < active:
            canvas.drawCircle(cx, cy, 11, fill("#e3a24a"))
            canvas.drawPath(poly([(cx - 5, cy), (cx - 1, cy + 4), (cx + 6, cy - 4)], closed=False),
                            stroke("#3b2216", 3))
        elif i == active:
            pr = 16 + 3 * math.sin(highlight_pulse * 6)
            canvas.drawCircle(cx, cy, pr + 6, fill("#ffd27a", 90))
            canvas.drawCircle(cx, cy, pr, fill("#ffd27a"))
            draw_text(canvas, str(i + 1), cx, cy + 7, 20, "#3b2216", weight=800)
        else:
            canvas.drawCircle(cx, cy, 9, fill("#8a6a55"))
    cx = x + 30 + active * step
    lab = STAGES[active]
    f = font(26, "Baloo2", 800)
    tw = f.measureText(lab) + 36
    canvas.drawRRect(skia.RRect.MakeRectXY(skia.Rect(cx - tw / 2, y + 44, cx + tw / 2, y + 82), 19, 19), fill("#ffd27a"))
    draw_text(canvas, lab, cx, y + 72, 26, "#3b2216", weight=800)
    canvas.restore()


def passport_stamp(canvas, country, x, y, size=180, appear=1.0, rot=-12, color="#b0302a", date="2026"):
    """Rubber stamp: country name in Romanian, double ring, small icon."""
    if appear <= 0:
        return
    k = 1.0 + 0.6 * (1 - ease(min(1, appear * 1.6)))
    a = min(1.0, appear * 2.0)
    canvas.save()
    canvas.translate(x, y)
    canvas.rotate(rot)
    canvas.scale(k, k)
    canvas.saveLayerAlpha(None, int(230 * a))
    r = size / 2
    canvas.drawCircle(0, 0, r, stroke(color, 7))
    canvas.drawCircle(0, 0, r * 0.82, stroke(color, 3))
    draw_text(canvas, country.upper(), 0, r * 0.14, size * 0.2 if len(country) < 8 else size * 0.16, color, weight=800)
    draw_text(canvas, "VIZAT", 0, -r * 0.38, size * 0.11, color, weight=800)
    for sx in (-1, 0, 1):
        star_shape(canvas, sx * r * 0.22, r * 0.5, size * 0.045, color)
    # ink texture: knock out speckles
    canvas.drawPaint(noise_paint(0.08, 2, 9, 0.6, blend=skia.BlendMode.kDstOut))
    canvas.restore()
    canvas.restore()


def star_shape(canvas, x, y, r, color):
    pts = []
    for k in range(10):
        a = -math.pi / 2 + k * math.pi / 5
        rr = r if k % 2 == 0 else r * 0.42
        pts.append((x + math.cos(a) * rr, y + math.sin(a) * rr))
    canvas.drawPath(poly(pts), fill(color))


def journal_page(canvas, x, y, w, h, title=None, appear=1.0):
    """Andrei's travel journal: open book with lined paper."""
    canvas.save()
    canvas.translate(x, y)
    cover = skia.RRect.MakeRectXY(skia.Rect(-14, -14, w + 14, h + 18), 20, 20)
    canvas.drawRRect(cover, blurred("#000000", 12, 90))
    canvas.drawRRect(cover, fill("#7a4a26"))
    canvas.drawRRect(cover, stroke(LINE, 3))
    for side in (0, 1):
        px = side * w / 2
        page = skia.RRect.MakeRectXY(skia.Rect(px + 4, 0, px + w / 2 - 4, h), 10, 10)
        canvas.drawRRect(page, fill("#fbf3df"))
        canvas.save()
        canvas.clipRRect(page, doAntiAlias=True)
        canvas.drawPaint(noise_paint(0.02, 3, 21 + side, 0.12, blend=skia.BlendMode.kMultiply))
        for k in range(1, int(h / 44)):
            canvas.drawLine(px + 30, k * 44 + 20, px + w / 2 - 30, k * 44 + 20, stroke("#b9d3e8", 2))
        sh = lin_grad((w / 2 - 60, 0), (w / 2, 0), [C("#000000", 0), C("#5a3a20", 70)]) if side == 0 else \
            lin_grad((w / 2, 0), (w / 2 + 60, 0), [C("#5a3a20", 70), C("#000000", 0)])
        canvas.drawRect(skia.Rect(px, 0, px + w / 2, h), grad_paint(sh))
        canvas.restore()
    canvas.drawLine(w / 2, 0, w / 2, h, stroke("#8a6a4a", 2))
    if title:
        draw_text(canvas, title, w / 4, 70, 46, "#5a3320", weight=700)
    canvas.restore()


# waypoints (lon, lat)
CITIES = {
    "RO": (26.1, 44.43), "Bucuresti": (26.1, 44.43), "Accra": (-0.19, 5.6), "Quito": (-78.47, -0.18),
    "Guayaquil": (-79.89, -2.19), "Bruxelles": (4.35, 50.85), "Antwerpen": (4.4, 51.22),
}
ROUTE_RO_GH = [(26.1, 44.43), (14, 36), (3, 22), (-0.19, 5.6)]
ROUTE_GH_EC = [(-0.19, 5.6), (-20, 3), (-38, -2), (-50, -1), (-64, -1.5), (-78.47, -0.18)]
# ship: Guayaquil -> Pacific -> Panama Canal -> Caribbean -> Atlantic -> English Channel -> Antwerp (facts.md)
ROUTE_SHIP = [(-79.89, -2.19), (-81.2, -0.5), (-80.4, 4.0), (-79.55, 8.6), (-79.7, 9.1), (-79.9, 9.6),
              (-77.5, 12.5), (-72, 16.5), (-66, 18.9), (-55, 25), (-40, 33), (-25, 40), (-12, 45.5),
              (-5.5, 48.6), (0.5, 50.2), (2.8, 51.3), (4.4, 51.22)]
ROUTE_BE_RO = [(4.35, 50.85), (12, 49), (19, 47), (26.1, 44.43)]
