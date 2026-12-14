"""More illustrated props for the film (icons, animals, objects). Same cel-shaded style as props.py."""
import math, random
import skia
from .gfx import (W, H, C, mix, darker, lighter, catmull, poly, ellipse, rrect, capsule, union, inter, diff, fill,
                  stroke, cel, flat, lin_grad, rad_grad, grad_paint, blurred, LINE, draw_text, ease, ease_out_back,
                  noise_paint, soft_light)
from .props import cocoa_bean, leaf, cocoa_pod


def pop(canvas, x, y, k):
    """scale-in transform helper around (x, y). returns False if invisible."""
    if k <= 0:
        return False
    kk = ease_out_back(min(1.0, k))
    canvas.save()
    canvas.translate(x, y)
    canvas.scale(kk, kk)
    canvas.translate(-x, -y)
    return True


# ------------------------------------------------------------------ weather / climate icons
def icon_sun(canvas, x, y, r, t=0.0, col="#ffc93a"):
    canvas.drawCircle(x, y, r * 2.0, blurred("#ffe58a", r * 0.6, 120))
    for k in range(12):
        a = k * math.pi / 6 + t * 0.6
        canvas.drawLine(x + math.cos(a) * r * 1.25, y + math.sin(a) * r * 1.25,
                        x + math.cos(a) * r * 1.7, y + math.sin(a) * r * 1.7, stroke("#ffb52a", r * 0.16))
    cel(canvas, ellipse(x, y, r, r), col, lw=3, sdist=r * 0.2, shadow="#f29a22")


def icon_cloud(canvas, x, y, s, col="#f4f8fc", shade="#b8c8dc"):
    c = union(ellipse(x, y, s * 0.8, s * 0.42), ellipse(x - s * 0.5, y + s * 0.06, s * 0.42, s * 0.32),
              ellipse(x + s * 0.45, y + s * 0.04, s * 0.48, s * 0.34), ellipse(x - s * 0.05, y - s * 0.26, s * 0.46, s * 0.4))
    cel(canvas, c, col, shadow=shade, lw=3, sdist=s * 0.12)


def icon_rain(canvas, x, y, s, t=0.0):
    icon_cloud(canvas, x, y, s, col="#dfe8f2", shade="#9fb3cc")
    for k in range(7):
        ph = (t * 1.6 + k * 0.37) % 1.0
        dx = x - s * 0.6 + k * s * 0.2
        dy = y + s * 0.35 + ph * s * 0.9
        canvas.drawLine(dx, dy, dx - s * 0.06, dy + s * 0.18, stroke("#4a8fd0", s * 0.06, int(255 * (1 - ph * 0.6))))


def icon_drop(canvas, x, y, s, col="#4aa3e0"):
    p = catmull([(x, y - s), (x + s * 0.55, y + s * 0.1), (x + s * 0.5, y + s * 0.55), (x, y + s * 0.8),
                 (x - s * 0.5, y + s * 0.55), (x - s * 0.55, y + s * 0.1)])
    cel(canvas, p, col, lw=3, sdist=s * 0.15)
    canvas.drawOval(skia.Rect(x - s * 0.28, y, x - s * 0.08, y + s * 0.35), fill("#ffffff", 170))


def icon_thermo(canvas, x, y, s, level=0.8, col="#e0432f"):
    tube = union(rrect(x - s * 0.16, y - s, s * 0.32, s * 1.5, s * 0.16), ellipse(x, y + s * 0.62, s * 0.3, s * 0.3))
    cel(canvas, tube, "#f8f8f8", lw=3, rim=False)
    canvas.drawCircle(x, y + s * 0.62, s * 0.2, fill(col))
    top = y + s * 0.5 - level * s * 1.35
    canvas.drawRoundRect(skia.Rect(x - s * 0.07, top, x + s * 0.07, y + s * 0.6), s * 0.07, s * 0.07, fill(col))
    for k in range(5):
        yy = y - s * 0.8 + k * s * 0.28
        canvas.drawLine(x + s * 0.18, yy, x + s * 0.3, yy, stroke(LINE, 2))


def icon_snowflake(canvas, x, y, s, col="#ffffff", a=255, rot=0.0):
    for k in range(6):
        ang = k * math.pi / 3 + rot
        ex, ey = x + math.cos(ang) * s, y + math.sin(ang) * s
        canvas.drawLine(x, y, ex, ey, stroke(col, s * 0.12, a))
        for f in (0.55,):
            bx, by = x + math.cos(ang) * s * f, y + math.sin(ang) * s * f
            for d in (-0.6, 0.6):
                canvas.drawLine(bx, by, bx + math.cos(ang + d) * s * 0.3, by + math.sin(ang + d) * s * 0.3,
                                stroke(col, s * 0.1, a))


def cross_out(canvas, x, y, s, k=1.0, col="#d8322a"):
    if k <= 0:
        return
    for i, (a0, a1) in enumerate((((-1, -1), (1, 1)), ((1, -1), (-1, 1)))):
        f = max(0.0, min(1.0, k * 2 - i))
        if f > 0:
            x0, y0 = x + a0[0] * s, y + a0[1] * s
            x1, y1 = x + a1[0] * s, y + a1[1] * s
            canvas.drawLine(x0, y0, lerp(x0, x1, f), lerp(y0, y1, f), stroke("#ffffff", s * 0.32))
            canvas.drawLine(x0, y0, lerp(x0, x1, f), lerp(y0, y1, f), stroke(col, s * 0.2))


def check_mark(canvas, x, y, s, k=1.0, col="#3a9a4a"):
    if k <= 0:
        return
    p = skia.Path(); p.moveTo(x - s, y); p.lineTo(x - s * 0.3, y + s * 0.7); p.lineTo(x + s, y - s * 0.8)
    m = skia.PathMeasure(p, False); seg = skia.Path(); m.getSegment(0, m.getLength() * min(1, k), seg, True)
    canvas.drawPath(seg, stroke("#ffffff", s * 0.42))
    canvas.drawPath(seg, stroke(col, s * 0.26))


def lerp(a, b, t):
    return a + (b - a) * t


# ------------------------------------------------------------------ thought bubbles / cards
def thought_bubble(canvas, x, y, w, h, appear=1.0, tail=None, bg="#fffaf0"):
    if appear <= 0:
        return False
    k = ease_out_back(min(1.0, appear))
    canvas.save()
    canvas.translate(x, y)
    canvas.scale(k, k)
    body = skia.Path()
    n = 12
    pts = []
    for i in range(n):
        a = i / n * 2 * math.pi
        pts.append(ellipse(math.cos(a) * w * 0.42, math.sin(a) * h * 0.38, w * 0.2, h * 0.2))
    b = union(ellipse(0, 0, w * 0.46, h * 0.42), *pts)
    canvas.drawPath(b, blurred("#000000", 8, 60))
    cel(canvas, b, bg, lw=3, rim=False, shadow="#ecdcc0", sdist=8)
    if tail:
        tx, ty = tail[0] - x, tail[1] - y
        for i, f in enumerate((0.55, 0.75, 0.9)):
            r = 14 - i * 4
            cel(canvas, ellipse(tx * f, ty * f, r, r), bg, lw=2.5, rim=False)
    canvas.restore()
    return True


def card(canvas, x, y, w, h, appear=1.0, bg="#fff8ea", border="#c8873f", rot=0.0, shadow=True):
    """Rounded paper card centered at x,y; returns True if drawn (caller draws content and restores)."""
    if appear <= 0:
        return False
    k = ease_out_back(min(1.0, appear))
    canvas.save()
    canvas.translate(x, y)
    canvas.rotate(rot)
    canvas.scale(k, k)
    r = skia.RRect.MakeRectXY(skia.Rect(-w / 2, -h / 2, w / 2, h / 2), 26, 26)
    if shadow:
        canvas.drawRRect(r, blurred("#000000", 14, 80))
    canvas.drawRRect(r, fill(bg))
    canvas.save(); canvas.clipRRect(r, doAntiAlias=True)
    canvas.drawPaint(noise_paint(0.02, 3, 31, 0.1, blend=skia.BlendMode.kMultiply))
    canvas.restore()
    canvas.drawRRect(r, stroke(border, 5))
    return True


# ------------------------------------------------------------------ garden: tomatoes & cucumbers
def tomato_plant(canvas, x, ground, s=1.0):
    canvas.drawLine(x, ground, x, ground - 150 * s, stroke("#3f7a2a", 7 * s))
    canvas.drawLine(x + 20 * s, ground, x + 20 * s, ground - 160 * s, stroke("#b08050", 5 * s))  # stake
    for k, (dx, dy, a) in enumerate(((-30, -60, -150), (28, -90, -30), (-26, -120, -160), (24, -140, -20))):
        leaf(canvas, x, ground + dy * s, 46 * s, a, color="#4f8a3a", width=0.45, lw=2)
    for dx, dy, r in ((-18, -70, 16), (16, -100, 18), (-10, -130, 14), (22, -55, 13)):
        cel(canvas, ellipse(x + dx * s, ground + dy * s, r * s, r * s * 0.92), "#e0432f", lw=2.4, sdist=5)
        canvas.drawPath(poly([(x + dx * s - 6 * s, ground + (dy - r) * s), (x + dx * s, ground + (dy - r - 5) * s),
                              (x + dx * s + 6 * s, ground + (dy - r) * s)]), fill("#3f7a2a"))


def cucumber(canvas, x, y, s=1.0, angle=0):
    canvas.save(); canvas.translate(x, y); canvas.rotate(angle)
    cel(canvas, capsule(-34 * s, 0, 34 * s, 0, 12 * s), "#5f9a3a", lw=2.4, sdist=5)
    for k in range(6):
        canvas.drawCircle(-24 * s + k * 10 * s, -4 * s + (k % 2) * 6 * s, 1.6 * s, fill("#d8e8a0"))
    canvas.restore()


def garden(canvas, x, ground, s=1.0):
    canvas.drawPath(rrect(x - 200 * s, ground - 10 * s, 400 * s, 60 * s, 10 * s), fill("#7a5030"))
    for k in range(3):
        tomato_plant(canvas, x - 140 * s + k * 90 * s, ground, s * 0.9)
    for k in range(4):
        leaf(canvas, x + 140 * s + (k % 2) * 30 * s, ground - 10 * s - k * 8 * s, 40 * s, -90 + k * 40,
             color="#4f8a3a", width=0.6, lw=2)
    cucumber(canvas, x + 150 * s, ground + 4 * s, s * 0.8, -12)


# ------------------------------------------------------------------ travel objects
def paper_plane(canvas, x, y, s, ang=0.0, col="#fffdf6"):
    canvas.save(); canvas.translate(x, y); canvas.rotate(ang)
    wing = poly([(30 * s, 0), (-26 * s, -18 * s), (-12 * s, 0), (-26 * s, 16 * s)])
    cel(canvas, wing, col, lw=2.6 * s, rim=False, shadow="#d8d0c0", sdist=3)
    canvas.drawPath(poly([(30 * s, 0), (-12 * s, 0), (-18 * s, 8 * s)]), fill("#e0d6c4"))
    canvas.drawLine(30 * s, 0, -12 * s, 0, stroke(LINE, 1.8 * s))
    canvas.restore()


def folded_map(canvas, x, y, w, h, rot=0.0):
    canvas.save(); canvas.translate(x, y); canvas.rotate(rot)
    for k in range(4):
        x0 = -w / 2 + k * w / 4
        col = "#efdcae" if k % 2 == 0 else "#e2cc98"
        canvas.drawPath(poly([(x0, -h / 2 + (k % 2) * 6), (x0 + w / 4, -h / 2 + ((k + 1) % 2) * 6),
                              (x0 + w / 4, h / 2 - ((k + 1) % 2) * 6), (x0, h / 2 - (k % 2) * 6)]), fill(col))
    canvas.drawPath(catmull([(-w * 0.35, -h * 0.1), (-w * 0.15, -h * 0.3), (0, -h * 0.05), (-w * 0.1, h * 0.2),
                             (-w * 0.3, h * 0.15)]), fill("#b8c890"))
    canvas.drawPath(catmull([(w * 0.1, -h * 0.25), (w * 0.35, -h * 0.2), (w * 0.3, h * 0.2), (w * 0.15, h * 0.25)]),
                    fill("#b8c890"))
    p = stroke("#c0392b", 3)
    p.setPathEffect(skia.DashPathEffect.Make([8, 6], 0))
    pa = skia.Path(); pa.moveTo(-w * 0.2, -h * 0.1); pa.quadTo(0, -h * 0.4, w * 0.25, 0)
    canvas.drawPath(pa, p)
    canvas.drawRect(skia.Rect(-w / 2, -h / 2, w / 2, h / 2), stroke(LINE, 3))
    canvas.restore()


def journal_closed(canvas, x, y, w, h, rot=0.0):
    canvas.save(); canvas.translate(x, y); canvas.rotate(rot)
    cel(canvas, rrect(-w / 2, -h / 2, w, h, 10), "#7a4a26", lw=3, sdist=8)
    canvas.drawRect(skia.Rect(w / 2 - 26, -h / 2, w / 2 - 14, h / 2), fill("#c8473a"))   # ribbon strap
    draw_text(canvas, "JURNAL", 0, -h * 0.12, h * 0.16, "#f6e3c0", weight=800)
    draw_text(canvas, "de călătorie", 0, h * 0.08, h * 0.1, "#f6e3c0", weight=700)
    canvas.restore()


def backpack(canvas, x, y, s, open_=0.0):
    from .characters import flag_ro
    cel(canvas, rrect(x - 90 * s, y - 120 * s, 180 * s, 230 * s, 50 * s), "#d9a521", lw=3.4, sdist=14)
    cel(canvas, rrect(x - 66 * s, y - 10 * s, 132 * s, 90 * s, 24 * s), "#c99418", lw=2.8, rim=False)
    flag_ro(canvas, x - 24 * s, y - 70 * s, 48 * s, 32 * s)
    flap = rrect(x - 90 * s, y - 130 * s - open_ * 40 * s, 180 * s, 60 * s, 26 * s)
    cel(canvas, flap, "#e2b02c", lw=3, rim=False)


# ------------------------------------------------------------------ Ghana things
KENTE = ["#f2b51c", "#1f8a4a", "#c8322a", "#1d1d1d", "#2f6fb8"]


def kente(canvas, x, y, w, h, t=0.0, wave=1.0, seed=3):
    """hand-woven cloth in narrow strips sewn together (geometric blocks, gold dominant)."""
    rnd = random.Random(seed)
    strips = 7
    sw = w / strips
    canvas.save()
    canvas.translate(x, y)
    for i in range(strips):
        x0 = i * sw
        dy = math.sin(t * 2 + i * 0.7) * 6 * wave
        rnd2 = random.Random(seed * 10 + i % 3)
        canvas.save()
        clip = rrect(x0, dy, sw - 1.5, h, 2)
        canvas.clipPath(clip, doAntiAlias=True)
        canvas.drawRect(skia.Rect(x0, dy, x0 + sw, dy + h), fill("#f2b51c"))
        yy = 0
        while yy < h:
            bh = rnd2.choice((24, 36, 48))
            kind = rnd2.randrange(4)
            ca, cb = rnd2.sample(KENTE, 2)
            if kind == 0:   # stripes across
                for k in range(0, bh, 8):
                    canvas.drawRect(skia.Rect(x0, dy + yy + k, x0 + sw, dy + yy + k + 4), fill(ca))
            elif kind == 1:   # checker
                for r in range(0, bh, 12):
                    for c in range(0, int(sw), 12):
                        if (r // 12 + c // 12) % 2 == 0:
                            canvas.drawRect(skia.Rect(x0 + c, dy + yy + r, x0 + c + 12, dy + yy + r + 12), fill(ca))
            elif kind == 2:   # diamond / zigzag
                canvas.drawRect(skia.Rect(x0, dy + yy, x0 + sw, dy + yy + bh), fill(cb))
                canvas.drawPath(poly([(x0 + sw / 2, dy + yy + 4), (x0 + sw - 6, dy + yy + bh / 2),
                                      (x0 + sw / 2, dy + yy + bh - 4), (x0 + 6, dy + yy + bh / 2)]), fill(ca))
            else:   # thin lengthwise lines
                for c in range(4, int(sw), 10):
                    canvas.drawRect(skia.Rect(x0 + c, dy + yy, x0 + c + 3, dy + yy + bh), fill(ca))
            yy += bh + 6
            canvas.drawRect(skia.Rect(x0, dy + yy - 6, x0 + sw, dy + yy), fill("#1d1d1d"))
        canvas.drawPaint(noise_paint(0.08, 2, 7 + i, 0.18, blend=skia.BlendMode.kMultiply))
        canvas.restore()
        canvas.drawPath(rrect(x0, dy, sw - 1.5, h, 2), stroke(darker("#1d1d1d", 0.0), 1.6))
        # stitches between strips
        if i > 0:
            for k in range(0, int(h), 14):
                canvas.drawLine(x0 - 2, dy + k, x0 + 2, dy + k + 6, stroke("#f8f0d8", 1.4))
    canvas.restore()


def drum(canvas, x, ground, s, t=0.0, hit=0.0):
    """goblet hand drum, carved wood, rope tension (generic West African percussion)."""
    body = catmull([(x - 70 * s, ground - 300 * s), (x + 70 * s, ground - 300 * s), (x + 60 * s, ground - 220 * s),
                    (x + 26 * s, ground - 140 * s), (x + 40 * s, ground), (x - 40 * s, ground),
                    (x - 26 * s, ground - 140 * s), (x - 60 * s, ground - 220 * s)], tension=0.4)
    cel(canvas, body, "#8a4a22", lw=3, sdist=12)
    for k in range(9):
        xx = x - 62 * s + k * 15.5 * s
        canvas.drawLine(xx, ground - 290 * s, x - 30 * s + k * 7.5 * s, ground - 190 * s, stroke("#e8d8a8", 2.4 * s))
    canvas.drawRect(skia.Rect(x - 50 * s, ground - 194 * s, x + 50 * s, ground - 184 * s), fill("#c8322a"))
    canvas.drawRect(skia.Rect(x - 50 * s, ground - 184 * s, x + 50 * s, ground - 176 * s), fill("#f2b51c"))
    head_y = ground - 300 * s + hit * 3 * s
    cel(canvas, ellipse(x, head_y, 72 * s, 16 * s), "#e8d2a8", lw=3, rim=False)


def football(canvas, x, y, r, rot=0.0):
    canvas.save(); canvas.translate(x, y); canvas.rotate(rot)
    cel(canvas, ellipse(0, 0, r, r), "#fafafa", lw=2.6, sdist=r * 0.25, shadow="#c8ccd2")
    pent = []
    for k in range(5):
        a = -math.pi / 2 + k * 2 * math.pi / 5
        pent.append((math.cos(a) * r * 0.34, math.sin(a) * r * 0.34))
    canvas.drawPath(poly(pent), fill("#2a2a2a"))
    for k in range(5):
        a = -math.pi / 2 + k * 2 * math.pi / 5
        canvas.drawLine(math.cos(a) * r * 0.34, math.sin(a) * r * 0.34, math.cos(a) * r * 0.85, math.sin(a) * r * 0.85,
                        stroke("#2a2a2a", 2))
    canvas.restore()


def car(canvas, x, ground, s, col="#d8462a", facing=1):
    canvas.save(); canvas.translate(x, ground); canvas.scale(facing * s, s)
    body = union(rrect(-120, -70, 240, 50, 18), rrect(-70, -112, 130, 52, 20))
    cel(canvas, body, col, lw=3, sdist=10)
    canvas.drawPath(rrect(-58, -104, 52, 38, 8), fill("#bcd8e8"))
    canvas.drawPath(rrect(2, -104, 50, 38, 8), fill("#bcd8e8"))
    for wx in (-70, 72):
        cel(canvas, ellipse(wx, -18, 24, 24), "#2a2a2a", lw=2.4, rim=False)
        canvas.drawCircle(wx, -18, 10, fill("#9aa0a8"))
    canvas.drawCircle(116, -52, 7, fill("#fff3b0"))
    canvas.restore()


def village(canvas, x, ground, s=1.0, seed=4):
    """green village among trees: rendered houses with metal/thatch roofs, gardens."""
    from .props import house, palm_tree
    rnd = random.Random(seed)
    for k in range(5):
        hx = x + k * 210 * s + rnd.uniform(-30, 30) * s
        palm_tree(canvas, hx - 60 * s, ground, rnd.uniform(260, 340) * s, lean=rnd.uniform(-0.15, 0.15), seed=k + seed)
    for k in range(4):
        hx = x + 40 * s + k * 230 * s
        house(canvas, hx, ground, 150 * s, 100 * s, wall=rnd.choice(["#e8c89a", "#f2dcb0", "#d9b080"]),
              roof=rnd.choice(["#9aa4ac", "#b8a070", "#8a5a3a"]), lw=2.4, windows=1)
    for k in range(18):
        bx = x - 100 * s + k * 60 * s
        canvas.drawCircle(bx, ground + 6 * s, rnd.uniform(26, 40) * s, fill(rnd.choice(["#3f7a2a", "#4f8a3a", "#2f6a2a"])))


# ------------------------------------------------------------------ Ecuador animals
def parrot(canvas, x, y, s, t=0.0, facing=1, body="#d8322a", wing="#2f6fb8", flap=0.0):
    canvas.save(); canvas.translate(x, y); canvas.scale(facing * s, s)
    tail = poly([(-20, 20), (-30, 110), (-14, 112), (0, 30)])
    cel(canvas, tail, body, lw=2.4, rim=False)
    canvas.drawPath(poly([(-24, 70), (-28, 110), (-18, 110)]), fill(wing))
    b = catmull([(0, -46), (22, -30), (24, 10), (10, 40), (-14, 36), (-22, 0), (-14, -34)])
    cel(canvas, b, body, lw=2.6, sdist=8)
    ang = -20 - 50 * flap
    canvas.save(); canvas.translate(-2, -10); canvas.rotate(ang)
    w = catmull([(0, 0), (16, 10), (14, 50), (0, 70), (-10, 40)])
    cel(canvas, w, wing, lw=2.4, rim=False)
    canvas.drawPath(catmull([(2, 6), (12, 14), (10, 30), (0, 30)]), fill("#f2c21c"))
    canvas.restore()
    canvas.drawPath(ellipse(10, -32, 9, 8), fill("#ffffff"))
    canvas.drawCircle(12, -32, 3.2, fill("#1a1a1a"))
    beak = catmull([(18, -38), (34, -32), (28, -18), (18, -22)])
    cel(canvas, beak, "#f0e6d0", lw=2.2, rim=False)
    canvas.restore()


def monkey(canvas, x, y, s, t=0.0, facing=1):
    """small capuchin-like monkey hanging from a branch by an arm and its tail."""
    canvas.save(); canvas.translate(x, y); canvas.scale(facing * s, s)
    sw = math.sin(t * 1.8) * 6
    canvas.rotate(sw)
    fur, face = "#6a4528", "#e8c8a0"
    canvas.drawPath(catmull([(10, 30), (40, 10), (50, -30), (40, -60), (30, -40), (34, -10), (14, 16)],
                            closed=False), stroke(LINE, 10))
    canvas.drawPath(catmull([(10, 30), (40, 10), (50, -30), (40, -60), (30, -40), (34, -10), (14, 16)],
                            closed=False), stroke(fur, 6))
    cel(canvas, capsule(0, 0, 0, -70, 10, 9), fur, lw=2.4, rim=False)     # arm up to branch
    body = ellipse(0, 40, 26, 36)
    cel(canvas, body, fur, lw=2.6, sdist=8)
    cel(canvas, ellipse(0, 48, 15, 22), "#a8805a", lw=0, rim=False)
    for dx in (-18, 18):
        cel(canvas, capsule(dx, 66, dx * 1.2, 100, 8, 7), fur, lw=2.4, rim=False)
    cel(canvas, capsule(-20, 26, -34, 56, 8, 7), fur, lw=2.4, rim=False)
    head = ellipse(0, -4, 26, 24)
    cel(canvas, head, fur, lw=2.6, sdist=6)
    cel(canvas, ellipse(2, 2, 18, 16), face, lw=2, rim=False)
    for ex in (-6, 10):
        canvas.drawCircle(ex, -2, 4.6, fill("#2a1a10"))
        canvas.drawCircle(ex + 1.4, -3.4, 1.4, fill("#ffffff"))
    canvas.drawArc(skia.Rect(-2, 6, 10, 14), 20, 140, False, stroke(LINE, 2))
    canvas.restore()


def frog(canvas, x, y, s, col="#3fbf4a", spots="#1a1a1a"):
    """small colourful tree frog (poison-dart style colours) on a leaf."""
    canvas.save(); canvas.translate(x, y); canvas.scale(s, s)
    for dx in (-1, 1):
        cel(canvas, ellipse(dx * 26, 14, 18, 9), col, lw=2.2, rim=False)
        for k in range(3):
            canvas.drawCircle(dx * (40 + k * 4), 20 - k * 6 + 6, 4, fill(lighter(col, 0.2)))
    body = ellipse(0, 0, 30, 20)
    cel(canvas, body, col, lw=2.6, sdist=6)
    for sx, sy, r in ((-10, 2, 4), (8, 6, 5), (16, -4, 3), (-2, 10, 3)):
        canvas.drawCircle(sx, sy, r, fill(spots))
    for dx in (-14, 14):
        cel(canvas, ellipse(dx, -16, 9, 9), col, lw=2.2, rim=False)
        canvas.drawCircle(dx, -16, 5, fill("#1a1a1a"))
        canvas.drawCircle(dx + 1.6, -17.6, 1.6, fill("#ffffff"))
    canvas.restore()


def tortoise(canvas, x, ground, s, t=0.0, facing=1):
    """giant tortoise (Galápagos): domed shell, long neck."""
    canvas.save(); canvas.translate(x, ground); canvas.scale(facing * s, s)
    step = math.sin(t * 1.5)
    for lx, ph in ((-60, 0), (50, 1)):
        cel(canvas, rrect(lx - 16 + step * (3 if ph else -3), -50, 36, 50, 14), "#8a8270", lw=2.6, rim=False)
    neck_y = -70 + math.sin(t * 0.8) * 4
    cel(canvas, capsule(80, -60, 130, neck_y - 20, 16, 13), "#8a8270", lw=2.6, rim=False)
    head = ellipse(140, neck_y - 26, 24, 17)
    cel(canvas, head, "#8a8270", lw=2.6, rim=False)
    canvas.drawCircle(150, neck_y - 30, 3.4, fill("#1a1a1a"))
    canvas.drawArc(skia.Rect(140, neck_y - 24, 162, neck_y - 14), 10, 90, False, stroke(LINE, 2))
    shell = catmull([(-110, -40), (-90, -110), (-20, -150), (60, -140), (110, -80), (110, -40)])
    cel(canvas, shell, "#5f5a4a", lw=3, sdist=12, shadow="#45402f")
    canvas.save(); canvas.clipPath(shell, doAntiAlias=True)
    for cx_, cy_ in ((-60, -80), (0, -110), (55, -95), (-20, -60), (40, -55), (85, -60), (-85, -55)):
        canvas.drawPath(poly([(cx_ + 26 * math.cos(a * math.pi / 3), cy_ + 22 * math.sin(a * math.pi / 3))
                              for a in range(6)]), stroke("#3a3528", 3))
    canvas.restore()
    canvas.restore()


# ------------------------------------------------------------------ history: vessel, drink, money, ship
def clay_vessel(canvas, x, ground, s, col="#b8683a", pattern="#5a2a14"):
    """ancient spouted clay vessel (generic Mayo-Chinchipe-like stirrup/spout form)."""
    body = catmull([(x - 70 * s, ground - 90 * s), (x - 60 * s, ground - 150 * s), (x, ground - 170 * s),
                    (x + 60 * s, ground - 150 * s), (x + 70 * s, ground - 90 * s), (x + 40 * s, ground),
                    (x - 40 * s, ground)], tension=0.4)
    spout = union(rrect(x - 14 * s, ground - 240 * s, 28 * s, 90 * s, 10 * s),
                  ellipse(x, ground - 240 * s, 18 * s, 8 * s))
    cel(canvas, spout, col, lw=3, sdist=6)
    cel(canvas, body, col, lw=3.2, sdist=16)
    canvas.save(); canvas.clipPath(body, doAntiAlias=True)
    for k in range(-4, 5):
        canvas.drawPath(poly([(x + k * 24 * s, ground - 110 * s), (x + k * 24 * s + 12 * s, ground - 128 * s),
                              (x + k * 24 * s + 24 * s, ground - 110 * s)], closed=False), stroke(pattern, 4 * s))
    canvas.drawPaint(noise_paint(0.05, 2, 13, 0.25, blend=skia.BlendMode.kMultiply))
    canvas.restore()


def cup_froth(canvas, x, ground, s, froth=1.0, t=0.0, col="#b8683a"):
    """clay cup with a frothy cocoa drink (bitter, with spices)."""
    cup = catmull([(x - 60 * s, ground - 130 * s), (x + 60 * s, ground - 130 * s), (x + 50 * s, ground - 20 * s),
                   (x + 36 * s, ground), (x - 36 * s, ground), (x - 50 * s, ground - 20 * s)], tension=0.3)
    cel(canvas, cup, col, lw=3.2, sdist=12)
    canvas.drawPath(ellipse(x, ground - 130 * s, 60 * s, 12 * s), fill("#5a2a14"))
    if froth > 0:
        rnd = random.Random(3)
        for k in range(16):
            bx = x + rnd.uniform(-52, 52) * s
            by = ground - 132 * s - rnd.uniform(0, 26) * s * froth + math.sin(t * 3 + k) * 2
            r = rnd.uniform(8, 16) * s * froth
            cel(canvas, ellipse(bx, by, r, r * 0.85), "#c8946a", lw=2, rim=False, shadow="#a8744a", sdist=3)


def chili(canvas, x, y, s, angle=0):
    canvas.save(); canvas.translate(x, y); canvas.rotate(angle)
    p = catmull([(-40 * s, 0), (-10 * s, -12 * s), (40 * s, -4 * s), (52 * s, 6 * s), (10 * s, 8 * s), (-36 * s, 10 * s)])
    cel(canvas, p, "#d8322a", lw=2.4, sdist=5)
    canvas.drawPath(capsule(-40 * s, 2 * s, -56 * s, -10 * s, 4 * s), fill("#3f7a2a"))
    canvas.restore()


def vanilla(canvas, x, y, s, angle=0):
    canvas.save(); canvas.translate(x, y); canvas.rotate(angle)
    for k in range(3):
        canvas.drawPath(capsule(-60 * s, k * 10 * s, 60 * s, k * 10 * s - 6 * s, 4 * s), fill("#3a2214"))
    canvas.restore()


def sailing_ship(canvas, x, y, s, t=0.0, facing=1):
    """old wooden sailing ship (about 500 years ago, generic)."""
    canvas.save(); canvas.translate(x, y + math.sin(t * 1.6) * 4 * s); canvas.scale(facing * s, s)
    canvas.rotate(math.sin(t * 1.2) * 2)
    hull = catmull([(-150, -40), (150, -50), (130, 10), (80, 40), (-90, 40), (-140, 0)], tension=0.4)
    cel(canvas, hull, "#7a4a26", lw=3, sdist=10)
    for k in range(5):
        canvas.drawCircle(-80 + k * 40, -10, 6, fill("#3a2214"))
    canvas.drawLine(-150, -40, -150, -80, stroke(LINE, 6))
    for mx, mh in ((-60, 210), (30, 250), (110, 170)):
        canvas.drawLine(mx, -40, mx, -40 - mh, stroke(LINE, 7))
        canvas.drawLine(mx, -40, mx, -40 - mh, stroke("#8a5a30", 4))
        for k, f in enumerate((0.35, 0.7)):
            sy = -40 - mh * f
            sail = catmull([(mx - 50, sy - 50), (mx + 50, sy - 50), (mx + 58, sy + 20), (mx - 58, sy + 20)], tension=0.25)
            canvas.save(); canvas.translate(math.sin(t * 2 + k) * 2, 0)
            cel(canvas, sail, "#f4ead2", lw=2.6, sdist=8, shadow="#d8c8a0")
            if k == 0 and mx == 30:
                canvas.drawLine(mx - 30, sy - 20, mx + 30, sy - 20, stroke("#c8322a", 10))
                canvas.drawLine(mx, sy - 44, mx, sy + 6, stroke("#c8322a", 10))
            canvas.restore()
    canvas.restore()


def waves(canvas, y, t, col="#2f7fb0", n=3, amp=10, x0=-100, x1=W + 100, a=255):
    for k in range(n):
        yy = y + k * 26
        pts = [(x, yy + math.sin(x * 0.02 + t * 2 + k) * amp) for x in range(int(x0), int(x1), 20)]
        pa = poly(pts + [(x1, H + 200), (x0, H + 200)])
        canvas.drawPath(pa, fill(mix(col, "#ffffff", 0.08 * (n - k)), a))
        canvas.drawPath(poly(pts, closed=False), stroke("#ffffff", 3, 120))


def sugar_cube(canvas, x, y, s, rot=0):
    canvas.save(); canvas.translate(x, y); canvas.rotate(rot)
    cel(canvas, rrect(-s / 2, -s / 2, s, s, s * 0.12), "#ffffff", lw=2.2, shadow="#d8dce2", sdist=s * 0.2)
    canvas.restore()


def avocado(canvas, x, y, s, angle=0):
    canvas.save(); canvas.translate(x, y); canvas.rotate(angle)
    p = catmull([(0, -40 * s), (22 * s, -10 * s), (28 * s, 22 * s), (0, 40 * s), (-28 * s, 22 * s), (-22 * s, -10 * s)])
    cel(canvas, p, "#3f6a2a", lw=2.6, sdist=6)
    canvas.restore()


def heart(canvas, x, y, s, col="#e0435a"):
    p = catmull([(x, y + s), (x - s, y), (x - s * 0.9, y - s * 0.6), (x - s * 0.45, y - s * 0.8), (x, y - s * 0.4),
                 (x + s * 0.45, y - s * 0.8), (x + s * 0.9, y - s * 0.6), (x + s, y)], tension=0.5)
    cel(canvas, p, col, lw=2.6, rim=False)
