"""Props for PART II (plantation → port): tools, fermentation boxes, drying tables, sacks, truck, crane, cargo ship,
calendar, ruler and small icons. Same cel-shaded paper style as props.py / props2.py."""
import math, random
import skia
from .gfx import (W, H, C, mix, darker, lighter, catmull, poly, ellipse, rrect, capsule, union, diff, inter, fill, stroke, cel,
                  lin_grad, grad_paint, blurred, LINE, draw_text, ease, ease_out_back, noise_paint, lerp)
from .props import cocoa_bean, leaf, cocoa_pod

BROWN = "#8a5a32"
WOOD = "#a8743a"


def machete(canvas, x, y, s=1.0, angle=0.0):
    """farm knife (shown only in an adult's hand)."""
    canvas.save(); canvas.translate(x, y); canvas.rotate(angle); canvas.scale(s, s)
    blade = catmull([(0, -8), (150, -14), (190, -4), (170, 10), (0, 8)], tension=0.3)
    cel(canvas, blade, "#c8ccd2", shadow="#9aa0a8", lw=2.4, sdist=6)
    canvas.drawLine(10, -2, 160, -6, stroke("#eef2f6", 2, 200))
    cel(canvas, rrect(-60, -10, 64, 20, 8), "#5a3a22", lw=2.4, rim=False)
    canvas.restore()


def wooden_box(canvas, x, ground, w, h, fill_k=1.0, stage="pulp", leaves=0.0, t=0.0, steam=0.0, seed=3):
    """fermentation box of planks; beans heap inside, banana leaves as a cover."""
    canvas.save(); canvas.translate(x, ground)
    back = rrect(-w / 2, -h, w, h, 6)
    canvas.drawPath(back, fill(darker(WOOD, 0.35)))
    rnd = random.Random(seed)
    if fill_k > 0:
        top = -h * (0.15 + 0.75 * fill_k)
        heap = catmull([(-w / 2 + 6, -6), (-w / 2 + 6, top + 18), (-w * 0.2, top), (w * 0.2, top - 6), (w / 2 - 6, top + 14),
                        (w / 2 - 6, -6)], tension=0.4)
        col = {"pulp": "#efe6d4", "mid": "#c89a6a", "fermented": "#8a5230", "dried": "#6a3c22"}[stage]
        cel(canvas, heap, col, lw=2, sdist=10, rim=False)
        canvas.save(); canvas.clipPath(heap, doAntiAlias=True)
        for k in range(int(w * h / 600)):
            bx, by = rnd.uniform(-w / 2, w / 2), rnd.uniform(top, 0)
            canvas.drawOval(skia.Rect(bx - 9, by - 5, bx + 9, by + 5), fill(darker(col, 0.25), 150))
        canvas.restore()
    # front planks
    for k in range(3):
        py = -h + k * h / 3
        r = rrect(-w / 2 - 6, py + h * 0.05, w + 12, h / 3 - 4, 4)
        cel(canvas, r, mix(WOOD, "#c89a5a", (k % 2) * 0.4), lw=2.4, sdist=5, rim=False)
        canvas.drawLine(-w / 2 + 20, py + h / 6, -w / 2 + w * 0.4, py + h / 6 + 2, stroke(darker(WOOD, 0.35), 2, 120))
    for sx in (-w / 2 - 8, w / 2 - 6):
        cel(canvas, rrect(sx, -h - 6, 14, h + 6, 4), darker(WOOD, 0.15), lw=2.2, rim=False)
    # banana leaf cover
    if leaves > 0:
        for k in range(4):
            f = min(1.0, max(0.0, leaves * 4 - k))
            if f <= 0:
                continue
            ang = (-8 + k * 6) * f + (1 - f) * -60
            leaf(canvas, -w / 2 + 10 + k * w * 0.26, -h - 4 - (1 - f) * 120, w * 0.7, ang, color="#5f9a3a", width=0.36,
                 lw=2, droop=0.05)
    if steam > 0:
        for k in range(3):
            ph = (t * 0.6 + k / 3) % 1
            sx = -w * 0.25 + k * w * 0.25
            p = skia.Path(); p.moveTo(sx, -h - 20)
            for j in range(1, 8):
                p.lineTo(sx + 10 * math.sin(j * 1.3 + t * 2 + k), -h - 20 - j * 18 - ph * 40)
            canvas.drawPath(p, stroke("#ffffff", 6, int(140 * steam * (1 - ph))))
    canvas.restore()


def drying_table(canvas, x, ground, w, beans="fermented", t=0.0, rake_x=None, seed=5, raised=True):
    """raised drying table (bamboo legs) with beans spread out in the sun."""
    canvas.save(); canvas.translate(x, ground)
    top = -160 if raised else -16
    if raised:
        for lx in (-w / 2 + 30, -w / 6, w / 6, w / 2 - 30):
            cel(canvas, rrect(lx - 8, top, 16, -top, 4), "#b89a5a", lw=2.2, rim=False)
    tray = rrect(-w / 2, top - 30, w, 34, 8)
    cel(canvas, tray, "#c8a86a", lw=2.6, sdist=6)
    rnd = random.Random(seed)
    col = {"fermented": "#8a5230", "dried": "#6a3c22", "mixed": "#7a4a2a"}[beans]
    for k in range(int(w / 7)):
        bx = rnd.uniform(-w / 2 + 14, w / 2 - 14)
        by = top - 30 + rnd.uniform(-10, 4)
        canvas.drawOval(skia.Rect(bx - 8, by - 5, bx + 8, by + 5), fill(mix(col, "#a8703a", rnd.uniform(0, 0.3))))
    canvas.restore()


def rake(canvas, x, y, s=1.0, angle=-30):
    canvas.save(); canvas.translate(x, y); canvas.rotate(angle); canvas.scale(s, s)
    canvas.drawLine(0, 0, 0, 260, stroke(LINE, 12))
    canvas.drawLine(0, 0, 0, 260, stroke("#b88a4a", 8))
    cel(canvas, rrect(-60, 250, 120, 18, 6), "#9a7040", lw=2.2, rim=False)
    for k in range(7):
        canvas.drawLine(-52 + k * 17, 268, -52 + k * 17, 284, stroke("#6a4a2a", 4))
    canvas.restore()


def tarp(canvas, x0, x1, y, k=1.0, t=0.0, col="#3f7ac0"):
    """plastic cover pulled over the drying table (k = how far it is pulled, 0..1)."""
    if k <= 0:
        return
    xe = x0 + (x1 - x0) * k
    sag = 14 * math.sin(t * 3)
    p = catmull([(x0 - 20, y + 30), (x0 - 10, y - 30), ((x0 + xe) / 2, y - 46 + sag), (xe + 10, y - 30), (xe + 20, y + 30),
                 ((x0 + xe) / 2, y + 10)], tension=0.4)
    cel(canvas, p, col, lw=2.6, sdist=10)
    for j in range(1, 5):
        xx = x0 + (xe - x0) * j / 5
        canvas.drawLine(xx, y - 34, xx + 8, y + 16, stroke(darker(col, 0.3), 2, 120))


def jute_sack(canvas, x, ground, s=1.0, tilt=0.0, label=None, tied=True):
    canvas.save(); canvas.translate(x, ground); canvas.rotate(tilt); canvas.scale(s, s)
    body = catmull([(-70, 0), (-80, -60), (-66, -150), (-40, -176), (40, -176), (66, -150), (80, -60), (70, 0)], tension=0.4)
    cel(canvas, body, "#c8a26a", shadow="#9a7a48", lw=3, sdist=16)
    canvas.save(); canvas.clipPath(body, doAntiAlias=True)
    for k in range(-90, 90, 9):
        canvas.drawLine(k, -190, k + 6, 10, stroke("#a8844e", 1.6, 110))
    for k in range(-190, 10, 9):
        canvas.drawLine(-90, k, 90, k + 3, stroke("#a8844e", 1.2, 80))
    canvas.restore()
    if tied:
        cel(canvas, catmull([(-30, -176), (0, -196), (30, -176), (0, -168)], tension=0.4), "#b8925a", lw=2.4, rim=False)
        canvas.drawLine(-26, -180, 26, -180, stroke("#7a5a32", 5))
    else:
        canvas.drawOval(skia.Rect(-42, -184, 42, -166), fill("#5a3a22"))
        for k in range(5):
            canvas.drawCircle(-24 + k * 12, -176 - (k % 2) * 4, 6, fill("#6a3c22"))
    if label:
        draw_text(canvas, label, 0, -70, 34, "#6b3a1e", weight=800)
    canvas.restore()


def truck(canvas, x, ground, s=1.0, t=0.0, facing=1, cargo=0, col="#2f7a8a", moving=0.0, boxes=False):
    """small cargo truck with an open bed of sacks (no logos)."""
    canvas.save(); canvas.translate(x, ground + math.sin(t * 18) * 1.5 * moving); canvas.scale(facing * s, s)
    bed = rrect(-260, -170, 300, 120, 10)
    cel(canvas, bed, "#9a7040", lw=3, sdist=10)
    for k in range(4):
        canvas.drawLine(-250, -150 + k * 26, 30, -150 + k * 26, stroke("#7a5430", 2, 140))
    # sacks on the bed
    for i in range(min(cargo, 8)):
        row, col_ = divmod(i, 4)
        if boxes:   # cardboard boxes of chocolate bars
            bx, by = -250 + col_ * 70, -170 - row * 56
            cel(canvas, rrect(bx, by - 54, 64, 54, 4), "#c99a5e", lw=2.4, sdist=4)
            canvas.drawLine(bx + 32, by - 54, bx + 32, by - 30, stroke("#e8d2a8", 6))
        else:
            jute_sack(canvas, -215 + col_ * 70, -164 - row * 58, 0.42, tilt=(i % 3 - 1) * 6)
    cab = catmull([(50, -50), (50, -210), (150, -210), (200, -130), (210, -50)], tension=0.15)
    cel(canvas, cab, col, lw=3, sdist=12)
    canvas.drawPath(catmull([(70, -190), (140, -190), (180, -134), (70, -134)], tension=0.1), fill("#bcd8e8"))
    cel(canvas, rrect(-270, -60, 490, 30, 8), "#4a4a4a", lw=2.6, rim=False)
    for wx in (-180, 130):
        canvas.save(); canvas.translate(wx, -26); canvas.rotate(-t * 400 * moving)
        cel(canvas, ellipse(0, 0, 38, 38), "#2a2a2a", lw=2.6, rim=False)
        canvas.drawCircle(0, 0, 16, fill("#9aa0a8"))
        canvas.drawLine(-14, 0, 14, 0, stroke("#6a6a6a", 4))
        canvas.restore()
    canvas.drawCircle(206, -80, 9, fill("#fff3b0"))
    canvas.restore()


def crane(canvas, x, ground, s=1.0, swing=0.0, hook_y=0.4, load=None, t=0.0):
    """harbour gantry crane; returns hook position (screen)."""
    canvas.save(); canvas.translate(x, ground); canvas.scale(s, s)
    col = "#e8a23a"
    for lx in (-120, 120):
        cel(canvas, poly([(lx - 18, 0), (lx + 18, 0), (lx + 10, -520), (lx - 10, -520)]), col, lw=3, sdist=8)
    for yy in (-160, -340):
        canvas.drawLine(-120, yy, 120, yy, stroke(LINE, 14)); canvas.drawLine(-120, yy, 120, yy, stroke(col, 9))
    for a, b in (((-120, -160), (120, -340)), ((120, -160), (-120, -340))):
        canvas.drawLine(*a, *b, stroke(LINE, 9)); canvas.drawLine(*a, *b, stroke(darker(col, 0.15), 5))
    boom = rrect(-260, -560, 720, 44, 8)
    cel(canvas, boom, col, lw=3, sdist=8)
    cel(canvas, rrect(-60, -620, 120, 64, 10), "#d8d0c0", lw=3, sdist=8)
    canvas.drawPath(rrect(-40, -608, 40, 30, 4), fill("#bcd8e8"))
    tx = -200 + 600 * swing
    cel(canvas, rrect(tx - 30, -520, 60, 22, 6), "#5a5a5a", lw=2.4, rim=False)
    hy = -500 + 420 * hook_y
    canvas.drawLine(tx - 10, -500, tx - 10, hy, stroke("#3a3a3a", 3))
    canvas.drawLine(tx + 10, -500, tx + 10, hy, stroke("#3a3a3a", 3))
    if load == "net":
        net = catmull([(tx - 80, hy + 10), (tx + 80, hy + 10), (tx + 70, hy + 110), (tx - 70, hy + 110)], tension=0.3)
        for i in range(6):
            jute_sack(canvas, tx - 55 + (i % 3) * 55, hy + 110 - (i // 3) * 46, 0.36)
        canvas.drawPath(net, stroke("#4a3a2a", 3))
        canvas.drawLine(tx, hy, tx - 70, hy + 20, stroke("#3a3a3a", 3))
        canvas.drawLine(tx, hy, tx + 70, hy + 20, stroke("#3a3a3a", 3))
    elif load == "container":
        cel(canvas, rrect(tx - 110, hy + 10, 220, 100, 6), "#c8462a", lw=3, sdist=10)
        for k in range(9):
            canvas.drawLine(tx - 100 + k * 25, hy + 18, tx - 100 + k * 25, hy + 102, stroke("#9a2a1a", 3))
    canvas.drawCircle(tx, hy, 10, fill("#3a3a3a"))
    canvas.restore()
    return x + tx * s, ground + hy * s


CONTAINER_COLS = ["#c8462a", "#2f6fb8", "#3f8a4a", "#e0a030", "#8a4ab0", "#d8d0c0"]


def cargo_ship(canvas, x, y, s=1.0, t=0.0, facing=1, stack=1.0, seed=4):
    """modern cargo ship with containers (no names or logos)."""
    canvas.save(); canvas.translate(x, y + math.sin(t * 1.3) * 3 * s); canvas.scale(facing * s, s)
    canvas.rotate(math.sin(t * 0.9) * 0.8)
    hull = catmull([(-520, -60), (480, -60), (560, -100), (520, 40), (-480, 50), (-530, 0)], tension=0.2)
    cel(canvas, hull, "#2f4c7e", lw=3.4, sdist=14)
    canvas.drawPath(inter(hull, shifted_rect(-600, 5, 1300, 200)), fill("#c8322a"))
    canvas.drawPath(hull, stroke(LINE, 3.4))
    rnd = random.Random(seed)
    n = int(14 * stack)
    for i in range(n):
        col_, row = i % 7, i // 7
        cx = -400 + col_ * 110
        cy = -60 - (row + 1) * 56
        c = CONTAINER_COLS[rnd.randrange(len(CONTAINER_COLS))]
        cel(canvas, rrect(cx, cy, 104, 54, 4), c, lw=2.2, sdist=6, rim=False)
        for k in range(5):
            canvas.drawLine(cx + 12 + k * 20, cy + 6, cx + 12 + k * 20, cy + 48, stroke(darker(c, 0.3), 2, 150))
    bridge = union(rrect(380, -240, 120, 180, 8), rrect(360, -260, 160, 34, 6))
    cel(canvas, bridge, "#f0ece2", lw=3, sdist=10)
    for k in range(3):
        canvas.drawPath(rrect(392 + k * 36, -220, 26, 20, 3), fill("#bcd8e8"))
    canvas.drawPath(rrect(470, -320, 22, 62, 4), fill("#c8322a"))
    canvas.restore()


def shifted_rect(x, y, w, h):
    p = skia.Path(); p.addRect(skia.Rect(x, y, x + w, y + h)); return p


def calendar(canvas, x, y, s, days_done, total=7, title=None, appear=1.0):
    """little wall calendar: days get ticked off."""
    if appear <= 0:
        return
    k = ease_out_back(min(1, appear))
    canvas.save(); canvas.translate(x, y); canvas.scale(s * k, s * k)
    w, h = 300, 230
    r = skia.RRect.MakeRectXY(skia.Rect(-w / 2, -h / 2, w / 2, h / 2), 18, 18)
    canvas.drawRRect(r, blurred("#000000", 10, 80))
    canvas.drawRRect(r, fill("#fffaf0"))
    canvas.drawRect(skia.Rect(-w / 2, -h / 2, w / 2, -h / 2 + 52), fill("#d8462a"))
    canvas.drawRRect(r, stroke(LINE, 3))
    for sx in (-80, 80):
        canvas.drawCircle(sx, -h / 2, 10, fill("#5a3a22"))
    if title:
        draw_text(canvas, title, 0, -h / 2 + 40, 32, "#fff3dc", weight=800)
    cols = 4 if total <= 8 else 7
    for i in range(total):
        cx = -w / 2 + 45 + (i % cols) * ((w - 90) / max(1, cols - 1))
        cy = -h / 2 + 100 + (i // cols) * 70
        canvas.drawCircle(cx, cy, 24, fill("#f2e6cc"))
        draw_text(canvas, str(i + 1), cx, cy + 10, 28, "#5a3320", weight=800)
        f = min(1.0, max(0.0, days_done - i))
        if f > 0:
            canvas.drawLine(cx - 20, cy - 20, cx - 20 + 40 * f, cy - 20 + 40 * f, stroke("#3a9a4a", 6))
    canvas.restore()


def ruler_v(canvas, x, ground, px_per_unit, units, label_fmt="{} m", marks=None, appear=1.0, col="#e0b040"):
    """vertical measuring stick from the ground up; marks = list of unit values to label."""
    if appear <= 0:
        return
    hgt = px_per_unit * units * min(1, appear)
    canvas.save(); canvas.translate(x, ground)
    cel(canvas, rrect(-16, -hgt, 32, hgt, 6), col, lw=2.6, rim=False)
    for u in range(int(units) + 1):
        y = -u * px_per_unit
        if -y > hgt:
            break
        canvas.drawLine(-16, y, 4, y, stroke(LINE, 3))
        if marks and u in marks:
            draw_text(canvas, label_fmt.format(u), -30, y + 12, 34, "#5a3320", weight=800, align="right")
    canvas.restore()


def ruler_h(canvas, x0, y, px_per_cm, cm, appear=1.0, marks=(0, 15, 30)):
    if appear <= 0:
        return
    L = px_per_cm * cm * min(1, appear)
    cel(canvas, rrect(x0, y, L, 40, 6), "#f2d27a", lw=2.6, rim=False)
    for k in range(int(cm) + 1):
        xx = x0 + k * px_per_cm
        if xx - x0 > L:
            break
        canvas.drawLine(xx, y, xx, y + (18 if k % 5 == 0 else 9), stroke(LINE, 2.4))
        if k in marks:
            draw_text(canvas, f"{k} cm", xx, y + 74, 30, "#5a3320", weight=800)


def hazelnut(canvas, x, y, s=1.0):
    canvas.save(); canvas.translate(x, y); canvas.scale(s, s)
    nut = catmull([(0, -40), (32, -18), (34, 18), (0, 40), (-34, 18), (-32, -18)], tension=0.5)
    cel(canvas, nut, "#a8703a", lw=2.6, sdist=10)
    cel(canvas, ellipse(0, -30, 30, 14), "#d8b07a", lw=2.2, rim=False)
    canvas.restore()


def melon(canvas, x, y, s=1.0, angle=0):
    canvas.save(); canvas.translate(x, y); canvas.rotate(angle); canvas.scale(s, s)
    body = ellipse(0, 0, 90, 56)
    cel(canvas, body, "#e8c84a", lw=2.8, sdist=12)
    for k in range(-2, 3):
        p = skia.Path(); p.moveTo(-80, k * 14); p.quadTo(0, k * 22, 80, k * 14)
        canvas.drawPath(p, stroke("#b89a2a", 2.4, 160))
    canvas.restore()


def coins(canvas, x, y, s=1.0, n=5):
    canvas.save(); canvas.translate(x, y); canvas.scale(s, s)
    for i in range(n):
        cel(canvas, ellipse(0, -i * 12, 46, 16), "#e8b83a", lw=2.4, sdist=4, rim=False)
    canvas.drawCircle(0, -(n - 1) * 12, 10, stroke("#b88a1a", 3))
    canvas.restore()


def handshake(canvas, x, y, s=1.0):
    canvas.save(); canvas.translate(x, y); canvas.scale(s, s)
    cel(canvas, capsule(-90, 10, -10, -6, 22), "#e8a878", lw=2.6, rim=False)
    cel(canvas, capsule(90, 10, 10, -6, 22), "#8a5a3a", lw=2.6, rim=False)
    cel(canvas, ellipse(0, -4, 34, 24), "#c88a5a", lw=2.6, rim=False)
    for k in range(3):
        canvas.drawLine(-14 + k * 12, -22, -10 + k * 12, 12, stroke(LINE, 2))
    canvas.restore()


def storehouse(canvas, x, ground, w=620, h=380):
    canvas.save(); canvas.translate(x, ground)
    wall = rrect(-w / 2, -h, w, h, 6)
    cel(canvas, wall, "#e8dcc0", lw=3, sdist=12)
    roof = poly([(-w / 2 - 40, -h + 10), (0, -h - 140), (w / 2 + 40, -h + 10)])
    cel(canvas, roof, "#9a5a3a", lw=3, sdist=12)
    canvas.drawPath(rrect(-90, -230, 180, 230, 6), fill("#5a3a22"))
    canvas.restore()


def sapling(canvas, x, ground, k=1.0):
    """young cocoa tree growing from a seedling (k 0..1)."""
    from .props import cocoa_tree
    if k < 0.35:
        h = 40 + 200 * k
        canvas.drawLine(x, ground, x, ground - h, stroke("#5a7a3a", 6))
        leaf(canvas, x, ground - h * 0.8, 50 + 60 * k, -140, color="#8ab84a", width=0.4, lw=1.6)
        leaf(canvas, x, ground - h * 0.9, 50 + 60 * k, -40, color="#a8303a" if k < 0.2 else "#8ab84a", width=0.4, lw=1.6)
    else:
        cocoa_tree(canvas, x, ground, 160 + 420 * (k - 0.35) / 0.65, seed=8, flowers=k > 0.9,
                   pods=[("yellow", 0.25, 1)] if k > 0.97 else [], detail=0.6)


def warning(canvas, x, y, s=1.0):
    canvas.save(); canvas.translate(x, y); canvas.scale(s, s)
    tri = catmull([(0, -60), (60, 44), (-60, 44)], tension=0.1)
    cel(canvas, tri, "#ffc93a", lw=4, rim=False)
    draw_text(canvas, "!", 0, 32, 80, "#3a2214", weight=800)
    canvas.restore()


def aroma(canvas, x, y, t, k=1.0, col="#a8703a", n=3):
    for j in range(n):
        ph = (t * 0.5 + j / n) % 1
        p = skia.Path(); p.moveTo(x - 30 + j * 30, y)
        for i in range(1, 9):
            p.lineTo(x - 30 + j * 30 + 12 * math.sin(i * 1.2 + t * 2 + j), y - i * 16 - ph * 40)
        canvas.drawPath(p, stroke(col, 5, int(170 * k * (1 - ph))))


def river(canvas, y, t, x0=-100, x1=W + 100, wdt=70):
    p = skia.Path(); p.moveTo(x0, y)
    for i in range(1, 21):
        xx = x0 + (x1 - x0) * i / 20
        p.lineTo(xx, y + 18 * math.sin(i * 0.7))
    canvas.drawPath(p, stroke("#4aa3e0", wdt))
    for k in range(10):
        xx = (x0 + ((t * 60 + k * 230) % (x1 - x0)))
        canvas.drawLine(xx, y - 6, xx + 40, y - 6, stroke("#d8f0ff", 4, 180))
