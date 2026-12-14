"""Illustrated props and nature elements (drawn from facts.md and the reference photos)."""
import math, random
import numpy as np
import skia
from .gfx import (C, mix, darker, lighter, catmull, poly, ellipse, rrect, capsule, union, inter, diff, fill, stroke,
                  cel, flat, lin_grad, rad_grad, grad_paint, blurred, textured, noise_paint, LINE, draw_text)


# ------------------------------------------------------------------ cocoa
POD_COLORS = {"green": ("#7fae3a", "#4f7a22"), "yellow": ("#e8c23a", "#b8862a"), "orange": ("#e8862a", "#b0541a"),
              "red": ("#c8402a", "#8a2418"), "purple": ("#8a3a5a", "#5a1f38")}


def cocoa_pod(canvas, x, y, length, angle=0.0, color="yellow", lw=2.6, stalk=True):
    """Elongated ribbed oval, pointed tip (facts.md: 15–30 cm, ribbed). (x,y) = stalk point, angle in degrees
    (0 = hanging straight down)."""
    base, dark = POD_COLORS[color]
    L, Wd = length, length * 0.44
    canvas.save()
    canvas.translate(x, y)
    canvas.rotate(angle)
    if stalk:
        canvas.drawLine(0, -4, 0, L * 0.1, stroke("#5a4a2a", L * 0.07))
    top = L * 0.08
    pts = [(0, top), (Wd * 0.42, top + L * 0.06), (Wd * 0.52, top + L * 0.35), (Wd * 0.44, top + L * 0.66),
           (Wd * 0.2, top + L * 0.88), (0, top + L), (-Wd * 0.2, top + L * 0.88), (-Wd * 0.44, top + L * 0.66),
           (-Wd * 0.52, top + L * 0.35), (-Wd * 0.42, top + L * 0.06)]
    pod = catmull(pts, tension=0.55)
    cel(canvas, pod, base, shadow=dark, light=lighter(base, 0.35), lw=lw, sdir=(-1, -0.6), sdist=Wd * 0.28,
        rimcol="#fff6c0")
    canvas.save()
    canvas.clipPath(pod, doAntiAlias=True)
    for k in (-0.3, -0.1, 0.1, 0.3):  # ridges
        p = skia.Path()
        p.moveTo(k * Wd * 0.7, top + 2)
        p.cubicTo(k * Wd * 1.7, top + L * 0.35, k * Wd * 1.5, top + L * 0.7, k * Wd * 0.2, top + L * 0.98)
        canvas.drawPath(p, stroke(dark, 2.2, 150))
        q = skia.Path(p); q.offset(-2.5, 0); canvas.drawPath(q, stroke(lighter(base, 0.4), 1.6, 110))
    canvas.drawOval(skia.Rect(-Wd * 0.33, top + L * 0.15, -Wd * 0.05, top + L * 0.5), blurred("#ffffff", Wd * 0.06, 90))
    canvas.drawPaint(noise_paint(0.09, 2, 3, 0.18, blend=skia.BlendMode.kMultiply))
    canvas.restore()
    canvas.drawPath(pod, stroke(LINE, lw))
    canvas.restore()


def cocoa_pod_open(canvas, x, y, length, color="yellow", n_beans=11, lw=2.6):
    """Pod cut lengthwise: white sweet-sour pulp with beans inside (facts.md: 20–60 beans in white pulp)."""
    base, dark = POD_COLORS[color]
    L, Wd = length, length * 0.5
    for side in (-1, 1):
        canvas.save()
        canvas.translate(x + side * Wd * 0.62, y)
        canvas.rotate(side * 8)
        half = catmull([(0, -L / 2), (Wd * 0.5, -L * 0.3), (Wd * 0.55, 0), (Wd * 0.5, L * 0.3), (0, L / 2),
                        (-Wd * 0.5, L * 0.3), (-Wd * 0.55, 0), (-Wd * 0.5, -L * 0.3)], tension=0.5)
        cel(canvas, half, base, shadow=dark, lw=lw)
        inner = catmull([(0, -L * 0.44), (Wd * 0.4, -L * 0.26), (Wd * 0.44, 0), (Wd * 0.4, L * 0.26), (0, L * 0.44),
                         (-Wd * 0.4, L * 0.26), (-Wd * 0.44, 0), (-Wd * 0.4, -L * 0.26)], tension=0.5)
        cel(canvas, inner, "#f6f1e6", shadow="#d8d0be", lw=lw * 0.8, rim=False)
        if side == 1:
            rnd = random.Random(4)
            for i in range(n_beans):
                f = (i + 0.5) / n_beans
                by = -L * 0.38 + f * L * 0.76
                for bx in (-Wd * 0.16, Wd * 0.16):
                    jitter = rnd.uniform(-2, 2)
                    bean = ellipse(bx + jitter, by, Wd * 0.13, L * 0.032)
                    cel(canvas, bean, "#e9dcc8", shadow="#c8b49a", lw=1.4, rim=False)
                    canvas.drawOval(skia.Rect(bx - Wd * 0.1, by - 2, bx + Wd * 0.06, by + 1), fill("#ffffff", 160))
        canvas.restore()


def cocoa_bean(canvas, x, y, s, stage="fresh", angle=0):
    """stage: fresh (purple-ish under white pulp), fermented (brown), dried (darker), roasted, nib."""
    col = {"fresh": "#7a4a6a", "pulp": "#f1ece0", "fermented": "#8a5230", "dried": "#6a3c22", "roasted": "#4a2614"}[stage]
    canvas.save()
    canvas.translate(x, y)
    canvas.rotate(angle)
    b = catmull([(0, -s), (s * 0.55, -s * 0.5), (s * 0.6, s * 0.3), (0, s), (-s * 0.6, s * 0.3), (-s * 0.55, -s * 0.5)])
    cel(canvas, b, col, lw=max(1.2, s * 0.12), sdist=s * 0.4)
    canvas.drawLine(0, -s * 0.7, 0, s * 0.7, stroke(darker(col, 0.3), max(1, s * 0.1), 150))
    canvas.restore()


def cocoa_flower(canvas, x, y, r):
    for k in range(5):
        a = k * 2 * math.pi / 5 - math.pi / 2
        canvas.drawCircle(x + math.cos(a) * r * 0.6, y + math.sin(a) * r * 0.6, r * 0.45, fill("#fbf2f4"))
        canvas.drawCircle(x + math.cos(a) * r * 0.6, y + math.sin(a) * r * 0.6, r * 0.45, stroke("#c98a9a", 1))
    canvas.drawCircle(x, y, r * 0.35, fill("#e7a6b8"))


def leaf(canvas, x, y, length, angle, color="#2f6a2a", vein=True, glossy=True, width=0.32, lw=2.0, droop=0.2):
    canvas.save()
    canvas.translate(x, y)
    canvas.rotate(angle)
    L, Wd = length, length * width
    p = skia.Path()
    p.moveTo(0, 0)
    p.cubicTo(Wd * 0.9, L * 0.15, Wd * 0.8, L * 0.7, droop * L * 0.2, L)
    p.cubicTo(-Wd * 0.8, L * 0.7, -Wd * 0.9, L * 0.15, 0, 0)
    p.close()
    canvas.drawPath(p, fill(color))
    canvas.drawPath(p, grad_paint(lin_grad((-Wd, 0), (Wd, 0), [C(lighter(color, 0.25), 150), C(color, 0),
                                                                    C(darker(color, 0.3), 120)])))
    if vein:
        canvas.drawLine(0, 2, droop * L * 0.18, L * 0.95, stroke(lighter(color, 0.35), max(1.2, L * 0.018), 180))
    if glossy:
        canvas.drawOval(skia.Rect(-Wd * 0.45, L * 0.2, -Wd * 0.1, L * 0.55), blurred("#ffffff", Wd * 0.12, 70))
    if lw:
        canvas.drawPath(p, stroke(darker(color, 0.55), lw))
    canvas.restore()


def cocoa_tree(canvas, x, ground, h, seed=1, pods=None, flowers=True, leaf_color="#2c5e2a", detail=1.0,
               trunk_col="#6e5a44", lw=3):
    """Cocoa tree: low fork (jorquette) into a few branches, big drooping glossy leaves, pods + small flowers
    directly on the trunk and thick branches (cauliflory, facts.md)."""
    rnd = random.Random(seed)
    tw = h * 0.055
    fork_y = ground - h * 0.38
    trunk = catmull([(x - tw * 1.3, ground), (x - tw * 0.9, ground - h * 0.12), (x - tw * 0.75, fork_y),
                     (x + tw * 0.75, fork_y), (x + tw * 0.95, ground - h * 0.12), (x + tw * 1.4, ground)], closed=True,
                    tension=0.4)
    branches = []
    for k, (ang, ln) in enumerate(((-38, 0.55), (-8, 0.6), (24, 0.52), (52, 0.45))):
        a = math.radians(ang + rnd.uniform(-6, 6) - 90)
        ex, ey = x + math.cos(a) * h * ln, fork_y + math.sin(a) * h * ln
        mx, my = x + math.cos(a) * h * ln * 0.5 + rnd.uniform(-10, 10), fork_y + math.sin(a) * h * ln * 0.5
        branches.append(((x, fork_y), (mx, my), (ex, ey)))
    # leaves behind
    canopy_leaves = []
    for (bx, by), (mx, my), (ex, ey) in branches:
        for i in range(int(14 * detail)):
            f = rnd.uniform(0.3, 1.15)
            px, py = bx + (ex - bx) * f + rnd.uniform(-h * 0.12, h * 0.12), by + (ey - by) * f + rnd.uniform(-h * 0.08, h * 0.1)
            canopy_leaves.append((px, py, h * rnd.uniform(0.14, 0.2), rnd.uniform(-75, 75)))
    canopy_leaves.sort(key=lambda l: l[1])
    for i, (px, py, ln, ang) in enumerate(canopy_leaves[: len(canopy_leaves) // 2]):
        col = mix(leaf_color, "#14321a", rnd.uniform(0.2, 0.5))
        leaf(canvas, px, py, ln, ang, col, lw=1.4, glossy=False)
    # branches
    for (bx, by), (mx, my), (ex, ey) in branches:
        br = skia.Path()
        br.moveTo(bx, by)
        br.quadTo(mx, my, ex, ey)
        canvas.drawPath(br, stroke(LINE, tw * 0.72 + lw * 2))
        canvas.drawPath(br, stroke(trunk_col, tw * 0.72))
        canvas.drawPath(br, stroke(lighter(trunk_col, 0.25), tw * 0.18, 140))
    cel(canvas, trunk, trunk_col, lw=lw, sdist=tw * 0.6)
    canvas.save()
    canvas.clipPath(trunk, doAntiAlias=True)
    canvas.drawPaint(noise_paint(0.06, 3, seed, 0.35, blend=skia.BlendMode.kMultiply))
    for k in range(6):  # bark marks
        yy = ground - rnd.uniform(0.05, 0.35) * h
        canvas.drawLine(x - tw * 0.5, yy, x + tw * 0.2, yy - 6, stroke(darker(trunk_col, 0.3), 2, 160))
    canvas.restore()
    # flowers on trunk and thick branches
    if flowers:
        for k in range(int(7 * detail)):
            fy = ground - rnd.uniform(0.08, 0.36) * h
            fx = x + rnd.choice((-1, 1)) * tw * rnd.uniform(0.6, 0.95)
            for j in range(3):
                cocoa_flower(canvas, fx + rnd.uniform(-6, 6), fy + rnd.uniform(-6, 6), h * 0.011)
    # pods on trunk and thick branches
    pods = pods if pods is not None else [("yellow", 0.22, -1), ("green", 0.3, 1), ("orange", 0.14, 1),
                                          ("red", 0.42, -1)]
    for col, hf, side in pods:
        if hf <= 0.37:
            px, py = x + side * tw * 0.85, ground - hf * h
        else:  # on a thick branch near the fork
            (bx, by), (mx, my), (ex, ey) = branches[0 if side < 0 else 2]
            px, py = bx + (mx - bx) * 0.5, by + (my - by) * 0.5 + 6
        cocoa_pod(canvas, px, py, h * 0.13, angle=side * -12, color=col, lw=2.2)
    # front leaves
    for i, (px, py, ln, ang) in enumerate(canopy_leaves[len(canopy_leaves) // 2:]):
        col = mix(leaf_color, "#4f8a3a", rnd.uniform(0.0, 0.4))
        leaf(canvas, px, py, ln, ang, col, lw=1.6)


def banana_plant(canvas, x, ground, h, seed=2, col="#5f9a3a", lw=2.4, bunch=False):
    rnd = random.Random(seed)
    stem = catmull([(x - h * 0.05, ground), (x - h * 0.035, ground - h * 0.55), (x + h * 0.035, ground - h * 0.55),
                    (x + h * 0.05, ground)], tension=0.3)
    cel(canvas, stem, "#7a8a3a", lw=lw)
    top = ground - h * 0.55
    for k in range(7):
        ang = -165 + k * 25 + rnd.uniform(-8, 8)
        a = math.radians(ang)
        L = h * rnd.uniform(0.5, 0.62)
        ex, ey = x + math.cos(a) * L, top + math.sin(a) * L * 0.55 + L * 0.25
        canvas.save()
        p = skia.Path()
        p.moveTo(x, top)
        cx_, cy_ = x + math.cos(a) * L * 0.5, top + math.sin(a) * L * 0.5 - L * 0.12
        p.quadTo(cx_, cy_, ex, ey)
        # leaf blade along the midrib
        n = 10
        pts_a, pts_b = [], []
        meas = skia.PathMeasure(p, False)
        tot = meas.getLength()
        for i in range(n + 1):
            pos, tan = meas.getPosTan(tot * i / n)
            nx, ny = -tan.y(), tan.x()
            wdt = h * 0.09 * math.sin(math.pi * min(1, i / n * 1.05 + 0.02))
            pts_a.append((pos.x() + nx * wdt, pos.y() + ny * wdt))
            pts_b.append((pos.x() - nx * wdt * 0.7, pos.y() - ny * wdt * 0.7))
        blade = catmull(pts_a + pts_b[::-1], tension=0.4)
        lc = mix(col, "#2f5a22", rnd.uniform(0, 0.4))
        cel(canvas, blade, lc, lw=lw * 0.8, sdist=8)
        canvas.drawPath(p, stroke(lighter(lc, 0.35), 2.4))
        # tears in the leaf
        for i in range(3, n, 2):
            ax, ay = pts_a[i]
            pos, tan = meas.getPosTan(tot * i / n)
            canvas.drawLine(ax, ay, (ax + pos.x()) / 2, (ay + pos.y()) / 2, stroke(darker(lc, 0.4), 1.6))
        canvas.restore()


def palm_tree(canvas, x, ground, h, lean=0.15, seed=3, lw=2.4, col="#3f8a3a"):
    rnd = random.Random(seed)
    tx, ty = x + lean * h, ground - h
    trunk_pts_l, trunk_pts_r = [], []
    for i in range(11):
        f = i / 10
        cx = x + lean * h * f * f
        cy = ground - h * f
        w = h * 0.03 * (1.3 - 0.5 * f)
        trunk_pts_l.append((cx - w, cy))
        trunk_pts_r.append((cx + w, cy))
    trunk = poly(trunk_pts_l + trunk_pts_r[::-1])
    cel(canvas, trunk, "#9a7a52", lw=lw)
    for i in range(1, 10):
        a, b = trunk_pts_l[i], trunk_pts_r[i]
        canvas.drawLine(a[0], a[1], b[0], b[1] + 3, stroke("#6a5032", 1.8))
    for k in range(9):
        ang = math.radians(-180 + k * 22.5 + rnd.uniform(-8, 8))
        L = h * rnd.uniform(0.34, 0.45)
        p = skia.Path()
        p.moveTo(tx, ty)
        ex, ey = tx + math.cos(ang) * L, ty + math.sin(ang) * L * 0.4 + L * 0.35
        p.quadTo(tx + math.cos(ang) * L * 0.55, ty - L * 0.18, ex, ey)
        lc = mix(col, "#1f4a22", rnd.uniform(0, 0.5))
        canvas.drawPath(p, stroke(darker(lc, 0.5), 5))
        canvas.drawPath(p, stroke(lc, 3))
        meas = skia.PathMeasure(p, False)
        tot = meas.getLength()
        for i in range(2, 22):
            pos, tan = meas.getPosTan(tot * i / 22)
            for s in (-1, 1):
                nx, ny = -tan.y() * s, tan.x() * s
                ln = h * 0.07 * math.sin(math.pi * i / 22)
                canvas.drawLine(pos.x(), pos.y(), pos.x() + nx * ln + tan.x() * ln * 0.6,
                                pos.y() + ny * ln + tan.y() * ln * 0.6 + ln * 0.35, stroke(lc, 3.2))
    for k in range(3):
        canvas.drawCircle(tx - 8 + k * 9, ty + 8, h * 0.022, fill("#6a5a2a"))


def mountain(canvas, pts, base_col, snow_line=None, snow_col="#f4f8fb", haze=0.0, sky="#bcd8ee", lw=0, seed=1, ridges=False):
    """pts: polygon top silhouette left->right; closes to the bottom of the screen."""
    pl = list(pts) + [(pts[-1][0], 1200), (pts[0][0], 1200)]
    p = poly(pl)
    col = mix(base_col, sky, haze)
    canvas.drawPath(p, fill(col))
    canvas.save()
    canvas.clipPath(p, doAntiAlias=True)
    b = p.computeTightBounds()
    canvas.drawRect(b, grad_paint(lin_grad((0, b.top()), (0, b.top() + 500), [C(lighter(col, 0.12), 255), C(col, 0)])))
    canvas.drawPaint(noise_paint(0.006, 3, seed, 0.25 * (1 - haze), blend=skia.BlendMode.kMultiply))
    if ridges:
        # shadow faces: from every local peak, a jagged ridge descends; the side away from the light is shaded
        rnd_r = random.Random(seed + 77)
        n = len(pts)
        peaks = [i for i in range(1, n - 1) if pts[i][1] <= pts[i - 1][1] and pts[i][1] <= pts[i + 1][1]]
        for i in peaks:
            px, py = pts[i]
            j = i + 1
            while j < n - 1 and pts[j + 1][1] >= pts[j][1]:
                j += 1
            ridge = [(px, py)]
            y_, x_ = py, px
            while y_ < 1200:
                y_ += rnd_r.uniform(40, 80)
                x_ += rnd_r.uniform(-14, 30)
                ridge.append((x_, y_))
            shade_poly = poly(ridge[::-1] + [(px, py)] + list(pts[i + 1:j + 1]) + [(pts[j][0], 1200)])
            canvas.drawPath(shade_poly, fill(darker(col, 0.28), int(150 * (1 - haze * 0.6))))
            # secondary ridges (gullies) on the lit side
            for k in range(3):
                gx = px - rnd_r.uniform(40, 220)
                gy = py + abs(gx - px) * 0.6 + rnd_r.uniform(10, 50)
                g = [(gx, gy)]
                for _ in range(6):
                    g.append((g[-1][0] + rnd_r.uniform(-8, 18), g[-1][1] + rnd_r.uniform(40, 70)))
                canvas.drawPath(poly(g, closed=False), stroke(darker(col, 0.25), 3 + rnd_r.random() * 3,
                                                               a=int(90 * (1 - haze * 0.6))))
    if snow_line is not None:
        rnd = random.Random(seed)
        snow = skia.Path()
        top_y = min(y for _, y in pts)
        sl = []
        xs = np.linspace(b.left(), b.right(), 40)
        for x_ in xs:
            sl.append((x_, snow_line + rnd.uniform(-25, 30) + (math.sin(x_ * 0.05) * 15)))
        reg = poly([(b.left(), -100)] + sl + [(b.right(), -100)])
        snow_p = inter(p, reg)
        canvas.drawPath(snow_p, fill(mix(snow_col, sky, haze * 0.8)))
        canvas.drawPath(snow_p, grad_paint(lin_grad((b.left(), 0), (b.right(), 0),
                                                    [C("#ffffff", 0), C("#9ab3cf", int(150 * (1 - haze)))])))
        # snow tongues down the gullies + shaded snow on the shadow side
        for k in range(10):
            i = rnd.randrange(2, len(sl) - 2)
            gx, top = sl[i]
            top -= 12
            ln = rnd.uniform(25, 70)
            wdt = rnd.uniform(10, 22)
            lean = rnd.uniform(-6, 10)
            tongue = inter(p, catmull([(gx - wdt, top), (gx - wdt * 0.45, top + ln * 0.5), (gx + lean, top + ln),
                                       (gx + wdt * 0.5, top + ln * 0.45), (gx + wdt, top)]))
            canvas.drawPath(tongue, fill(mix(snow_col, sky, haze * 0.8), 235))
        if ridges:
            n = len(pts)
            for i in range(1, n - 1):
                if pts[i][1] <= pts[i - 1][1] and pts[i][1] <= pts[i + 1][1]:
                    px, py = pts[i]
                    sh = inter(snow_p, poly([(px, py - 5), (px + 400, py - 5), (px + 400, 1200), (px + 40, 1200)]))
                    canvas.drawPath(sh, fill("#9fb4d4", int(150 * (1 - haze * 0.5))))
    canvas.restore()
    if lw:
        canvas.drawPath(poly(pts, closed=False), stroke(darker(col, 0.4), lw))


def cloud(canvas, x, y, s, col="#ffffff", a=230, shade="#c9dcef"):
    parts = [ellipse(x, y, s * 0.9, s * 0.45), ellipse(x - s * 0.55, y + s * 0.08, s * 0.5, s * 0.35),
             ellipse(x + s * 0.5, y + s * 0.05, s * 0.55, s * 0.38), ellipse(x - s * 0.1, y - s * 0.25, s * 0.5, s * 0.42)]
    c = union(*parts)
    canvas.drawPath(c, fill(col, a))
    canvas.save()
    canvas.clipPath(c, doAntiAlias=True)
    canvas.drawRect(skia.Rect(x - s * 2, y + s * 0.05, x + s * 2, y + s), fill(shade, int(a * 0.6)))
    canvas.restore()


def house(canvas, x, ground, w, h, wall="#f4efe6", roof="#b0472e", lw=2.4, windows=2, door=True, snow=False):
    body = rrect(x, ground - h, w, h, 2)
    cel(canvas, body, wall, lw=lw, sdist=6)
    r = poly([(x - w * 0.08, ground - h), (x + w / 2, ground - h - w * 0.42), (x + w * 1.08, ground - h)])
    cel(canvas, r, roof, lw=lw, sdist=6)
    if snow:
        sn = catmull([(x - w * 0.1, ground - h + 2), (x + w / 2, ground - h - w * 0.44), (x + w * 1.1, ground - h + 2),
                      (x + w * 0.8, ground - h - w * 0.12), (x + w / 2, ground - h - w * 0.3), (x + w * 0.2, ground - h - w * 0.1)])
        flat(canvas, sn, "#f7fbff", lw=lw * 0.8)
    for i in range(windows):
        wx = x + w * (i + 1) / (windows + 1) - w * 0.08
        canvas.drawRect(skia.Rect(wx, ground - h * 0.75, wx + w * 0.16, ground - h * 0.45), fill("#ffd98a" if snow else "#5a7a9a"))
        canvas.drawRect(skia.Rect(wx, ground - h * 0.75, wx + w * 0.16, ground - h * 0.45), stroke(LINE, 1.6))
    if door:
        canvas.drawRect(skia.Rect(x + w * 0.42, ground - h * 0.38, x + w * 0.58, ground), fill("#7a4a2a"))


def fruit(canvas, kind, x, y, s, angle=0):
    canvas.save()
    canvas.translate(x, y)
    canvas.rotate(angle)
    if kind == "mango":
        p = catmull([(0, -s), (s * 0.7, -s * 0.5), (s * 0.75, s * 0.4), (0, s), (-s * 0.65, s * 0.5), (-s * 0.6, -s * 0.5)])
        canvas.drawPath(p, grad_paint(lin_grad((-s, -s), (s, s), ["#e8462a", "#f4a62a", "#9ab83a"])))
        canvas.drawPath(p, stroke(LINE, 2))
        canvas.drawOval(skia.Rect(-s * 0.4, -s * 0.6, -s * 0.05, -s * 0.1), blurred("#ffffff", s * 0.12, 120))
    elif kind == "papaya":
        p = catmull([(0, -s * 1.3), (s * 0.55, -s * 0.6), (s * 0.7, s * 0.6), (0, s * 1.2), (-s * 0.7, s * 0.6), (-s * 0.55, -s * 0.6)])
        canvas.drawPath(p, grad_paint(lin_grad((-s, 0), (s, 0), ["#f2a23a", "#e8c24a", "#8ab03a"])))
        canvas.drawPath(p, stroke(LINE, 2))
    elif kind == "papaya_half":
        p = catmull([(0, -s * 1.3), (s * 0.6, -s * 0.6), (s * 0.7, s * 0.6), (0, s * 1.2), (-s * 0.7, s * 0.6), (-s * 0.6, -s * 0.6)])
        canvas.drawPath(p, fill("#f08a3a"))
        canvas.drawPath(p, stroke(LINE, 2))
        inner = catmull([(0, -s * 0.7), (s * 0.3, -s * 0.2), (s * 0.3, s * 0.5), (0, s * 0.8), (-s * 0.3, s * 0.5), (-s * 0.3, -s * 0.2)])
        canvas.drawPath(inner, fill("#3a2a24"))
        for k in range(8):
            canvas.drawCircle(math.sin(k * 1.7) * s * 0.18, -s * 0.4 + k * s * 0.15, s * 0.08, fill("#1a120e"))
    elif kind == "banana":
        for k in range(4):
            canvas.save()
            canvas.rotate(-20 + k * 13)
            p = skia.Path()
            p.moveTo(0, 0)
            p.cubicTo(s * 0.6, s * 0.3, s * 1.3, s * 0.2, s * 1.6, -s * 0.3)
            p.cubicTo(s * 1.25, s * 0.0, s * 0.6, s * 0.05, 0, -s * 0.22)
            p.close()
            canvas.drawPath(p, fill("#f2d23a"))
            canvas.drawPath(p, grad_paint(lin_grad((0, -s * 0.3), (0, s * 0.3), [C("#fff2a0", 140), C("#c8a02a", 120)])))
            canvas.drawPath(p, stroke(LINE, 2))
            canvas.restore()
        canvas.drawCircle(0, -s * 0.1, s * 0.12, fill("#5a4a2a"))
    elif kind == "pineapple":
        body = ellipse(0, 0, s * 0.62, s * 0.9)
        canvas.drawPath(body, fill("#d8a03a"))
        canvas.save()
        canvas.clipPath(body, doAntiAlias=True)
        for k in range(-6, 7):
            canvas.drawLine(-s + k * s * 0.25, -s, s + k * s * 0.25, s, stroke("#9a6a22", 2))
            canvas.drawLine(s + k * s * 0.25, -s, -s + k * s * 0.25, s, stroke("#9a6a22", 2))
        canvas.restore()
        canvas.drawPath(body, stroke(LINE, 2))
        for k in range(7):
            a = -90 + (k - 3) * 18
            leaf(canvas, 0, -s * 0.8, s * 0.9, a + 180 + 0, "#3f7a3a", vein=False, glossy=False, width=0.18, lw=1.4)
    canvas.restore()


def chocolate_bar(canvas, x, y, w, h, kind="milk", wrapper=True, broken=False, angle=0, label=True):
    """Invented neutral wrapper (no real brand): cream paper band with a cocoa-pod drawing and 'CIOCOLATĂ'."""
    col = {"dark": "#3a1d10", "milk": "#6b3a1e", "white": "#f1e6cf"}[kind]
    canvas.save()
    canvas.translate(x, y)
    canvas.rotate(angle)
    bar = rrect(-w / 2, -h / 2, w, h, 8)
    cel(canvas, bar, col, lw=2.6, sdist=8, rimcol="#c89a6a" if kind != "white" else "#ffffff")
    nx, ny = 6, 3
    canvas.save()
    canvas.clipPath(bar, doAntiAlias=True)
    for i in range(1, nx):
        canvas.drawLine(-w / 2 + w * i / nx, -h / 2, -w / 2 + w * i / nx, h / 2, stroke(darker(col, 0.35), 3))
        canvas.drawLine(-w / 2 + w * i / nx + 3, -h / 2, -w / 2 + w * i / nx + 3, h / 2, stroke(lighter(col, 0.25), 1.6, 150))
    for j in range(1, ny):
        canvas.drawLine(-w / 2, -h / 2 + h * j / ny, w / 2, -h / 2 + h * j / ny, stroke(darker(col, 0.35), 3))
    canvas.restore()
    if wrapper:
        ww = w * 0.55
        wr = rrect(-w / 2 - 6, -h / 2 - 6, ww, h + 12, 6)
        cel(canvas, wr, "#f3e3c2", lw=2.6, sdist=6, shadow="#d8bf92")
        canvas.save()
        canvas.clipPath(wr, doAntiAlias=True)
        canvas.drawRect(skia.Rect(-w / 2 - 6, -h / 2 - 6, -w / 2 - 6 + ww, -h / 2 + 10), fill("#8a3a22"))
        canvas.drawRect(skia.Rect(-w / 2 - 6, h / 2 - 10, -w / 2 - 6 + ww, h / 2 + 6), fill("#8a3a22"))
        canvas.restore()
        if label:
            draw_text(canvas, "CIOCOLATĂ", -w / 2 - 6 + ww / 2, -h * 0.08, max(10, h * 0.16), "#6b2a14", weight=800)
            cocoa_pod(canvas, -w / 2 - 6 + ww / 2, h * 0.02, h * 0.34, angle=-90, color="orange", lw=1.4, stalk=False)
    canvas.restore()


def snowflakes(canvas, t, region, n=140, seed=5, size=(2, 6), speed=60, a=230):
    x0, y0, x1, y1 = region
    rnd = random.Random(seed)
    for i in range(n):
        sx = rnd.uniform(x0, x1)
        sp = speed * rnd.uniform(0.6, 1.4)
        r = rnd.uniform(*size)
        yy = (rnd.uniform(0, 1) * (y1 - y0) + t * sp) % (y1 - y0) + y0
        xx = sx + math.sin(t * 0.8 + i) * 12
        canvas.drawCircle(xx, yy, r, blurred("#ffffff", r * 0.35, a))
