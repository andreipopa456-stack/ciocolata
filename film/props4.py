"""Props for PART III – Belgium and the chocolate factory (scenes 11–18).
Everything generic and brand-free: stainless steel, white tiles, chocolate browns."""
import math, random
import skia
from .gfx import (W, H, C, mix, darker, lighter, catmull, poly, ellipse, rrect, capsule, union, inter, diff, fill, stroke,
                  cel, lin_grad, rad_grad, grad_paint, blurred, LINE, draw_text, ease, ease_out_back, noise_paint, lerp,
                  shifted)
from .props import cocoa_bean, chocolate_bar, cocoa_pod, leaf
from .props2 import sugar_cube, icon_snowflake, icon_thermo, cross_out, check_mark
from .envs import layer

STEEL, STEEL_D, STEEL_L = "#c9d1d8", "#8e99a4", "#e8edf1"
CHOC, CHOC_D, CHOC_L = "#6b3a1e", "#3a1d10", "#9a5a30"
BUTTER = "#f2dc8a"
POWDER = "#8a4a26"


def _clamp(x):
    return max(0.0, min(1.0, x))


# ------------------------------------------------------------------ Brussels
GUILD_COLS = ["#e8d6b0", "#d8b98a", "#c8a070", "#ead9bd", "#d4b58c", "#e2c9a0"]


def guild_house(c, x, ground, w, h, col, seed=1, gold=True):
    """tall narrow gabled facade with a stepped or curved top, many windows, gold trims (generic, no landmark copy)."""
    r = random.Random(seed)
    top = ground - h
    kind = r.choice(["step", "curve", "point"])
    if kind == "step":
        pts = [(x, ground), (x, top + 90)]
        st = 4
        for k in range(st):
            xx0 = x + k * w / (2 * st)
            yy = top + 90 - (k + 1) * 90 / st
            pts += [(xx0 + w / (2 * st), top + 90 - k * 90 / st), (xx0 + w / (2 * st), yy)]
        pts += [(x + w / 2, top - 10)]
        right = [(2 * x + w - px, py) for (px, py) in reversed(pts[1:-1])]
        pts += right + [(x + w, ground)]
        body = poly(pts)
    elif kind == "curve":
        body = union(rrect(x, top + 80, w, h - 80, 2),
                     catmull([(x + 10, top + 100), (x + w * 0.2, top + 40), (x + w / 2, top - 20), (x + w * 0.8, top + 40),
                              (x + w - 10, top + 100), (x + w / 2, top + 120)], tension=0.4))
    else:
        body = poly([(x, ground), (x, top + 70), (x + w / 2, top - 30), (x + w, top + 70), (x + w, ground)])
    cel(c, body, col, lw=3, sdist=14, shadow=darker(col, 0.25))
    # windows: 4 floors × 2–3 columns, arches on the first floor
    ncol = 3 if w > 230 else 2
    for fl in range(4):
        yy = ground - 150 - fl * 100
        if yy < top + 70:
            break
        for k in range(ncol):
            wx = x + w * (k + 0.5) / ncol - 22
            win = rrect(wx, yy - 70, 44, 70, 20 if fl == 0 else 4)
            c.drawPath(win, fill("#5a7a9a"))
            c.drawPath(win, grad_paint(lin_grad((wx, yy - 70), (wx + 44, yy), [C("#cfe4f2", 200), C("#5a7a9a", 0)])))
            c.drawPath(win, stroke(LINE, 2.2))
            c.drawLine(wx + 22, yy - 70, wx + 22, yy, stroke(LINE, 1.6))
    if gold:
        for fl in range(1, 4):
            yy = ground - 150 - fl * 100 + 18
            if yy > top + 80:
                c.drawLine(x + 6, yy, x + w - 6, yy, stroke("#d8a830", 4))
        c.drawCircle(x + w / 2, top + 40, 10, fill("#e0b040"))
        c.drawCircle(x + w / 2, top + 40, 10, stroke(LINE, 2))
    # ground floor door / shop arch
    d = rrect(x + w / 2 - 34, ground - 100, 68, 100, 30)
    c.drawPath(d, fill("#6a3a22"))
    c.drawPath(d, stroke(LINE, 2.4))


def brussels_square(c, t=0.0, cam=None):
    """a sunny old square with gabled guild houses and cobblestones (inspired by the Grand-Place, simplified)."""
    cam = cam or {}
    c.drawRect(skia.Rect(0, 0, W, H), grad_paint(lin_grad((0, 0), (0, H * 0.7), ["#7fb6e6", "#cfe6f6", "#f4ecd8"])))
    from .props import cloud
    cloud(c, (300 + t * 10) % (W + 400) - 200, 150, 120, a=220)
    cloud(c, (1300 + t * 6) % (W + 400) - 200, 110, 90, a=200)
    layer(c, cam, 0.5)
    # tall town-hall-like tower in the far back (generic)
    tw = rrect(1500, 120, 90, 700, 4)
    cel(c, tw, "#d8c49a", lw=2.6, sdist=10)
    c.drawPath(poly([(1500, 120), (1545, -10), (1590, 120)]), fill("#b8a070"))
    c.drawPath(poly([(1500, 120), (1545, -10), (1590, 120)]), stroke(LINE, 2.6))
    for k in range(6):
        c.drawRect(skia.Rect(1528, 180 + k * 95, 1562, 230 + k * 95), fill("#6a7a8a"))
    c.restore()
    layer(c, cam, 0.75)
    x = -120
    k = 0
    while x < W + 200:
        w = 210 + (k * 53) % 90
        h = 560 + (k * 97) % 180
        guild_house(c, x, 840, w, h, GUILD_COLS[k % len(GUILD_COLS)], seed=k + 3)
        x += w + 6
        k += 1
    c.restore()
    layer(c, cam, 0.95)
    c.drawRect(skia.Rect(-400, 830, W + 400, H + 300), grad_paint(lin_grad((0, 830), (0, H), ["#cdbfa6", "#a8987c"])))
    for row in range(14):
        yy = 840 + row * row * 2.2 + row * 10
        off = (row % 2) * 30
        for col in range(-2, 40):
            xx = col * 60 + off
            c.drawRoundRect(skia.Rect(xx, yy, xx + 52, yy + 8 + row * 1.4), 4, 4, fill("#bcae94"))
    c.restore()


# ------------------------------------------------------------------ pralines
def praline(c, x, y, s=1.0, kind=0, cut=False, angle=0.0):
    """filled chocolate bonbon; cut=True shows the creamy filling inside."""
    col = [CHOC_D, CHOC, "#f1e6cf", "#5a2a14"][kind % 4]
    c.save(); c.translate(x, y); c.rotate(angle); c.scale(s, s)
    shapes = [rrect(-40, -30, 80, 60, 18), ellipse(0, 0, 40, 34),
              catmull([(0, -40), (40, -6), (26, 34), (-26, 34), (-40, -6)], tension=0.3),
              rrect(-36, -36, 72, 72, 14)]
    body = shapes[kind % 4]
    cel(c, body, col, lw=2.6, sdist=8, rimcol="#e0b48a" if kind % 4 != 2 else "#ffffff")
    if cut:
        inside = inter(body, rrect(-60, -2, 120, 60, 0))
        c.drawPath(inside, fill(col))
        c.drawPath(inter(body, ellipse(0, 10, 26, 18)), fill(["#e8c27a", "#c8803a", "#e89aa0", "#f3e3c2"][kind % 4]))
        c.drawLine(-40, -2, 40, -2, stroke(darker(col, 0.3), 2.4))
    else:
        # decoration swirl
        p = skia.Path(); p.moveTo(-18, -6)
        for i in range(1, 12):
            p.lineTo(-18 + i * 3.4, -6 + 6 * math.sin(i * 1.1))
        c.drawPath(p, stroke(lighter(col, 0.35) if kind % 4 != 2 else "#c8a070", 3.4))
    c.restore()


def praline_box(c, x, y, s=1.0, n=6, appear=1.0):
    """open gift box (plain, no brand) with pralines in paper cups."""
    if appear <= 0:
        return
    k = ease_out_back(min(1, appear))
    c.save(); c.translate(x, y); c.scale(s * k, s * k)
    lid = rrect(-230, -230, 460, 120, 16)
    cel(c, lid, "#c0532a", lw=3, sdist=10)
    c.drawLine(0, -230, 0, -110, stroke("#e8c27a", 12))
    box = rrect(-240, -100, 480, 230, 18)
    cel(c, box, "#8a3a22", lw=3, sdist=12)
    c.drawRoundRect(skia.Rect(-220, -84, 220, 112), 12, 12, fill("#f3e3c2"))
    for i in range(n):
        cx = -150 + (i % 3) * 150
        cy = -30 + (i // 3) * 95
        c.drawCircle(cx, cy + 6, 44, fill("#7a4a2a"))
        for a in range(16):
            ang = a * math.pi / 8
            c.drawLine(cx + math.cos(ang) * 32, cy + 6 + math.sin(ang) * 32, cx + math.cos(ang) * 44,
                       cy + 6 + math.sin(ang) * 44, stroke("#5a3018", 2))
        praline(c, cx, cy, 0.72, kind=i)
    c.restore()


# ------------------------------------------------------------------ hygiene room
def hygiene_room(c, t=0.0, cam=None):
    """white-tiled changing room before the production hall: sink, coat hooks, posters with pictograms."""
    cam = cam or {}
    layer(c, cam, 0.6)
    c.drawRect(skia.Rect(-400, -200, W + 400, 860), fill("#f2f5f7"))
    for i in range(-4, 40):
        c.drawLine(i * 80, -200, i * 80, 860, stroke("#dfe5ea", 2))
    for j in range(0, 12):
        c.drawLine(-400, j * 80, W + 400, j * 80, stroke("#dfe5ea", 2))
    c.drawRect(skia.Rect(-400, 560, W + 400, 590), fill("#cfd8df"))
    # coat hooks with white coats and caps
    for k in range(4):
        hx = 1180 + k * 170
        c.drawCircle(hx, 240, 9, fill(STEEL_D))
        coat = catmull([(hx - 50, 260), (hx + 50, 260), (hx + 66, 560), (hx - 66, 560)], tension=0.15)
        cel(c, coat, "#fbfbf8", lw=2.6, sdist=12, shadow="#d6dbe2")
        c.drawLine(hx, 270, hx, 540, stroke("#d6dbe2", 3))
        c.drawPath(poly([(hx - 22, 262), (hx, 320), (hx + 22, 262)]), fill("#e8ecef"))
    # door to the hall with a round window
    d = rrect(60, 200, 300, 620, 12)
    cel(c, d, "#dfe5ea", lw=3, sdist=10)
    c.drawCircle(210, 380, 70, fill("#bcdcef"))
    c.drawCircle(210, 380, 70, stroke(STEEL_D, 6))
    c.restore()
    layer(c, cam, 0.9)
    c.drawRect(skia.Rect(-400, 840, W + 400, H + 300), grad_paint(lin_grad((0, 840), (0, H), ["#dde3e8", "#c2cbd2"])))
    for k in range(-10, 30):
        c.drawLine(k * 140, 840, k * 140 - 260, H + 100, stroke("#cdd5db", 2))
    c.restore()


def sink(c, x, ground, s=1.0, water=0.0, t=0.0, soap=0.0):
    """stainless steel wash basin on a pedestal; water stream + soap bubbles."""
    c.save(); c.translate(x, ground); c.scale(s, s)
    cel(c, rrect(-26, -360, 52, 360, 6), STEEL_D, lw=2.6)
    basin = catmull([(-170, -400), (170, -400), (150, -330), (90, -300), (-90, -300), (-150, -330)], tension=0.3)
    cel(c, basin, STEEL, lw=3, sdist=14, rimcol="#ffffff")
    c.drawOval(skia.Rect(-160, -412, 160, -388), fill("#a8b2bc"))
    # faucet
    fau = union(rrect(-12, -520, 24, 120, 8), capsule(0, -510, 70, -510, 13), capsule(70, -510, 70, -480, 11))
    cel(c, fau, STEEL_L, lw=2.6)
    if water > 0:
        a = int(200 * _clamp(water))
        p = skia.Path(); p.moveTo(70, -476)
        for i in range(1, 10):
            p.lineTo(70 + math.sin(t * 20 + i) * 1.6, -476 + i * 8)
        c.drawPath(p, stroke("#9fd4f4", 12, a))
        c.drawPath(p, stroke("#e8f6ff", 4, a))
        for i in range(5):
            ph = (t * 2.5 + i / 5) % 1
            c.drawCircle(70 + (i - 2) * 16 * ph, -400 + 6 * ph, 6 * (1 - ph), stroke("#c8eaff", 2, a))
    if soap > 0:
        for i in range(12):
            ph = (t * 0.6 + i / 12) % 1
            bx = -80 + (i * 37) % 160 + math.sin(t * 2 + i) * 10
            by = -410 - ph * 140
            c.drawCircle(bx, by, (6 + (i % 4) * 3) * _clamp(soap), stroke("#bfe6ff", 2.4, int(220 * (1 - ph))))
            c.drawCircle(bx - 2, by - 2, 2, fill("#ffffff", int(200 * (1 - ph))))
    c.restore()


def coat_icon(c, x, y, s=1.0):
    c.save(); c.translate(x, y); c.scale(s, s)
    body = union(catmull([(-40, -50), (40, -50), (52, 60), (-52, 60)], tension=0.15),
                 capsule(-40, -44, -64, 40, 16), capsule(40, -44, 64, 40, 16))
    cel(c, body, "#fbfbf8", lw=3, sdist=8, shadow="#d6dbe2")
    c.drawPath(poly([(-16, -52), (0, -10), (16, -52)]), fill("#7fa6c7"))
    c.drawLine(0, -10, 0, 56, stroke("#d6dbe2", 3))
    for k in range(3):
        c.drawCircle(4, 4 + k * 18, 3, fill(STEEL_D))
    c.restore()


def cap_icon(c, x, y, s=1.0):
    c.save(); c.translate(x, y); c.scale(s, s)
    cap = union(inter(ellipse(0, 10, 62, 52), rrect(-80, -60, 160, 66, 0)), rrect(-66, -2, 132, 18, 9))
    cel(c, cap, "#fcfcfa", lw=3, sdist=6, shadow="#d9dde3")
    for k in range(-3, 4):
        c.drawLine(k * 16, -34 + abs(k) * 4, k * 18, 4, stroke("#e2e6ea", 2))
    c.restore()


def hands_icon(c, x, y, s=1.0, t=0.0):
    """two hands rubbing with soap bubbles."""
    from .part1 import hand_icon
    c.save(); c.translate(x, y); c.scale(s, s)
    rub = math.sin(t * 8) * 6
    hand_icon(c, -22 + rub, 10, 46)
    hand_icon(c, 22 - rub, 4, 46)
    for i in range(6):
        ph = (t * 0.8 + i / 6) % 1
        c.drawCircle(-50 + i * 20, -40 - ph * 40, 6 + (i % 3) * 2, stroke("#8ccfff", 3, int(255 * (1 - ph))))
    c.restore()


def no_touch_icon(c, x, y, s=1.0, k=1.0):
    from .part1 import hand_icon
    c.save(); c.translate(x, y); c.scale(s, s)
    c.drawCircle(0, 0, 70, fill("#ffffff"))
    c.drawCircle(0, 0, 70, stroke("#d8322a", 12))
    hand_icon(c, 4, 26, 52)
    c.drawLine(-48, 48, 48, -48, stroke("#d8322a", 12 * min(1, k * 1.5)))
    c.restore()


def sparkle(c, x, y, r, k=1.0, col="#ffffff"):
    if k <= 0:
        return
    rr = r * ease_out_back(min(1, k))
    p = poly([(x, y - rr), (x + rr * 0.22, y - rr * 0.22), (x + rr, y), (x + rr * 0.22, y + rr * 0.22), (x, y + rr),
              (x - rr * 0.22, y + rr * 0.22), (x - rr, y), (x - rr * 0.22, y - rr * 0.22)])
    c.drawPath(p, fill(col, int(240 * min(1, k * 2))))
    c.drawPath(p, stroke("#c8a040", 2, int(200 * min(1, k * 2))))


# ------------------------------------------------------------------ bean cleaning & sorting
def bean_sack_open(c, x, ground, s=1.0, k=1.0):
    from .props3 import jute_sack
    jute_sack(c, x, ground, s, tied=False, label="cacao")


def sieve_machine(c, x, ground, s=1.0, t=0.0, run=1.0, debris=1.0, seed=3):
    """vibrating cleaning sieve: hopper → shaking mesh tray → clean beans out the end; dust, small stones and leaf
    bits fall through into a bin below."""
    r = random.Random(seed)
    c.save(); c.translate(x, ground); c.scale(s, s)
    shake = math.sin(t * 40) * 4 * run
    # frame
    for lx in (-300, 280):
        cel(c, rrect(lx, -300, 26, 300, 4), STEEL_D, lw=2.4)
    # debris bin
    binp = rrect(-240, -120, 420, 120, 10)
    cel(c, binp, "#9aa6b0", lw=2.6)
    # hopper
    hop = poly([(-330, -640), (-130, -640), (-180, -470), (-280, -470)])
    cel(c, hop, STEEL, lw=2.6, sdist=12)
    for i in range(9):
        cocoa_bean(c, -310 + i * 20, -630 + (i % 2) * 8, 12, stage="dried", angle=i * 40)
    # tray (tilted)
    c.save(); c.translate(shake, 0); c.rotate(6)
    tray = rrect(-320, -440, 620, 60, 8)
    cel(c, tray, STEEL_L, lw=2.6)
    for i in range(30):
        c.drawLine(-300 + i * 20, -432, -300 + i * 20, -388, stroke(STEEL_D, 2))
    # beans riding on the tray
    for i in range(14):
        bx = -300 + ((i * 47 + t * 90 * run) % 600)
        cocoa_bean(c, bx, -448, 14, stage="dried", angle=(i * 53 + t * 60) % 360)
    c.restore()
    # falling debris
    if debris > 0:
        for i in range(18):
            ph = (t * 0.9 + i / 18) % 1
            dx = -220 + (i * 61) % 380
            dy = -370 + ph * 240
            a = int(255 * _clamp(debris) * (1 - ph * 0.3))
            kind = i % 3
            if kind == 0:     # dust puff
                c.drawCircle(dx, dy, 10 + ph * 14, fill("#c8b89a", int(a * 0.5 * (1 - ph))))
            elif kind == 1:   # small stone
                c.drawOval(skia.Rect(dx - 9, dy - 7, dx + 9, dy + 7), fill("#8a8a86", a))
                c.drawOval(skia.Rect(dx - 9, dy - 7, dx + 9, dy + 7), stroke(LINE, 1.6, a))
            else:             # leaf bit
                c.save(); c.translate(dx, dy); c.rotate(ph * 300 + i * 20)
                c.drawPath(catmull([(-12, 0), (0, -6), (12, 0), (0, 6)]), fill("#6a8a3a", a))
                c.restore()
    # collected debris in the bin
    for i in range(12):
        dx = -200 + (i * 37) % 340
        c.drawOval(skia.Rect(dx - 8, -40 - (i % 3) * 8, dx + 8, -28 - (i % 3) * 8), fill(["#8a8a86", "#6a8a3a", "#b8a888"][i % 3]))
    c.restore()


def sort_belt(c, x, y, w, t, speed=80, removed=1.0, seed=5):
    """flat belt of beans; bad ones (broken, dark, flat) are flagged and pushed off."""
    c.save(); c.translate(x, y)
    cel(c, rrect(0, 0, w, 40, 20), "#5a646e", lw=3)
    for k in range(int(w / 40) + 2):
        xx = (k * 40 + t * speed) % (w + 40) - 20
        if 10 < xx < w - 10:
            c.drawLine(xx, 6, xx, 34, stroke("#3f474f", 2))
    for lx in (40, w - 70):
        cel(c, rrect(lx, 40, 30, 220, 4), STEEL_D, lw=2.4)
    n = int(w / 34)
    for i in range(n * 2):
        xx = (i * 34 + t * speed) % (w + 60) - 30
        if not (0 < xx < w):
            continue
        bad = (i * 7 + seed) % 9 == 0
        yy = -10 - (i % 2) * 8
        if bad:
            if removed > 0 and xx > w * 0.55:
                # pushed off: arcs down to the front
                f = _clamp((xx - w * 0.55) / 120)
                yy += f * f * 160
                xx += f * 40
            c.save(); c.translate(xx, yy); c.rotate(i * 30)
            c.drawOval(skia.Rect(-12, -6, 12, 6), fill("#3a2a22"))
            c.drawLine(-6, -6, 4, 6, stroke("#1a1010", 2))
            c.drawOval(skia.Rect(-12, -6, 12, 6), stroke(LINE, 1.6))
            c.restore()
            if xx < w * 0.55:
                c.drawCircle(xx, yy, 20, stroke("#d8322a", 3))
        else:
            cocoa_bean(c, xx, yy, 14, stage="dried", angle=(i * 41) % 180)
    c.restore()


# ------------------------------------------------------------------ cracking, grinding, pressing
def nib(c, x, y, s, rot=0, col="#6a3a1e"):
    c.save(); c.translate(x, y); c.rotate(rot)
    p = poly([(-s, -s * 0.4), (-s * 0.2, -s * 0.8), (s * 0.9, -s * 0.3), (s * 0.6, s * 0.6), (-s * 0.5, s * 0.7)])
    c.drawPath(p, fill(col))
    c.drawPath(p, stroke(LINE, 1.6))
    c.drawLine(-s * 0.4, -s * 0.2, s * 0.4, s * 0.1, stroke(lighter(col, 0.3), 1.4))
    c.restore()


def bean_crack(c, x, y, s, k):
    """one big roasted bean: k 0..1 → cracks, the thin shell flies off, nibs remain."""
    c.save(); c.translate(x, y); c.scale(s, s)
    if k < 0.35:
        q = k / 0.35
        body = ellipse(0, 0, 120, 70)
        cel(c, body, "#7a4422", lw=3, sdist=14)
        c.drawLine(-80, -10, 80, 10, stroke("#4a2412", 3))
        if q > 0.3:
            p = skia.Path(); p.moveTo(-40, -60)
            for i, (px, py) in enumerate([(-20, -20), (-34, 10), (0, 30), (-10, 60)]):
                if i / 4 < (q - 0.3) / 0.7:
                    p.lineTo(px, py)
            c.drawPath(p, stroke(LINE, 4))
    else:
        q = ease(_clamp((k - 0.35) / 0.65))
        # shell halves fly off
        for sd in (-1, 1):
            c.save(); c.translate(sd * q * 260, -q * 120 + q * q * 260); c.rotate(sd * q * 60)
            shell = diff(ellipse(0, 0, 124, 74), ellipse(sd * -30, 0, 120, 70))
            shell = inter(shell, rrect(0 if sd > 0 else -200, -100, 200, 200, 0))
            cel(c, shell, "#8a5a32", lw=2.4, rim=False)
            c.restore()
        # nibs: the inside breaks into small pieces
        r = random.Random(4)
        for i in range(14):
            ang = r.uniform(0, 2 * math.pi)
            d = r.uniform(0, 60) * (0.4 + q)
            nib(c, math.cos(ang) * d, math.sin(ang) * d * 0.6 + q * 20, 18, rot=r.uniform(0, 360), col="#6a3a1e")
    c.restore()


def grinder(c, x, ground, s=1.0, t=0.0, run=1.0, flow=1.0):
    """melangeur-style grinder: hopper with nibs on top, two granite stones turning in a steel bowl, a spout pouring
    thick cocoa mass into a tub."""
    c.save(); c.translate(x, ground); c.scale(s, s)
    for lx in (-200, 176):
        cel(c, rrect(lx, -260, 24, 260, 4), STEEL_D, lw=2.4)
    bowl = catmull([(-260, -560), (260, -560), (240, -330), (160, -260), (-160, -260), (-240, -330)], tension=0.3)
    cel(c, bowl, STEEL, lw=3, sdist=24, shadow=STEEL_D, rimcol="#ffffff")
    c.drawOval(skia.Rect(-250, -590, 250, -530), fill("#a8b2bc"))
    c.drawOval(skia.Rect(-230, -580, 230, -540), fill(CHOC))
    # rotating stones (seen from the front, top part visible)
    for k in range(2):
        a = t * 2.0 * run + k * math.pi
        sx = math.cos(a) * 120
        depth = math.sin(a)
        c.save(); c.translate(sx, -590 - 10 * depth)
        st = rrect(-50, -40, 100, 60, 20)
        cel(c, st, "#9a958c", lw=2.4, sdist=8)
        for d in range(4):
            c.drawCircle(-30 + d * 20, -14 + (d % 2) * 12, 3, fill("#6a655c"))
        c.restore()
    c.drawLine(0, -700, 0, -590, stroke(STEEL_D, 16))
    cel(c, rrect(-60, -740, 120, 50, 10), STEEL_D, lw=2.4)
    # hopper with nibs
    hop = poly([(-320, -820), (-180, -820), (-200, -640), (-260, -640)])
    cel(c, hop, STEEL_L, lw=2.6)
    for i in range(10):
        nib(c, -300 + (i * 13) % 110, -800 + (i // 4) * 12, 9, rot=i * 47)
    if run > 0:
        for i in range(5):
            ph = (t * 1.6 + i / 5) % 1
            nib(c, -230, -640 + ph * 70, 7, rot=i * 60 + t * 200)
    # spout + flowing cocoa mass
    cel(c, rrect(200, -360, 120, 36, 12), "#aeb8c2", lw=2.4)
    if flow > 0:
        fl = skia.Path(); fl.moveTo(300, -326)
        for k in range(10):
            fl.lineTo(300 + math.sin(t * 5 + k) * 3, -326 + k * 22 * _clamp(flow))
        c.drawPath(fl, stroke(CHOC, 22))
        c.drawPath(fl, stroke(CHOC_L, 6, 180))
    tub = rrect(220, -140, 170, 140, 16)
    cel(c, tub, STEEL, lw=2.6)
    c.drawOval(skia.Rect(226, -150, 384, -124), fill(CHOC))
    c.restore()


def cocoa_mass_bowl(c, x, y, s=1.0, t=0.0):
    c.save(); c.translate(x, y); c.scale(s, s)
    bowl = catmull([(-110, -20), (110, -20), (80, 60), (-80, 60)], tension=0.3)
    cel(c, bowl, "#f4f1ec", lw=3, sdist=10, shadow="#d6d0c6")
    c.drawOval(skia.Rect(-104, -38, 104, -4), fill(CHOC))
    c.drawArc(skia.Rect(-60, -32, 60, -10), 200 + t * 40, 140, False, stroke(CHOC_L, 4))
    c.drawOval(skia.Rect(-104, -38, 104, -4), stroke(LINE, 2.6))
    c.restore()


def butter_block(c, x, y, s=1.0):
    c.save(); c.translate(x, y); c.scale(s, s)
    top = poly([(-80, -30), (20, -60), (100, -30), (0, 0)])
    front = poly([(-80, -30), (0, 0), (0, 60), (-80, 30)])
    side = poly([(0, 0), (100, -30), (100, 30), (0, 60)])
    cel(c, front, BUTTER, lw=2.6, rim=False)
    cel(c, side, darker(BUTTER, 0.12), lw=2.6, rim=False)
    cel(c, top, lighter(BUTTER, 0.3), lw=2.6, rim=False)
    c.restore()


def powder_pile(c, x, ground, s=1.0, k=1.0):
    c.save(); c.translate(x, ground); c.scale(s, s * max(0.05, k))
    pile = catmull([(-120, 0), (-70, -40), (-20, -90), (20, -92), (70, -44), (120, 0)], closed=False)
    p = skia.Path(pile); p.close()
    cel(c, p, POWDER, lw=2.6, sdist=10, rim=False)
    c.drawPaint(noise_paint(0.3, 1, 7, 0.0))
    r = random.Random(3)
    for i in range(40):
        px, py = r.uniform(-90, 90), r.uniform(-70, -6)
        if abs(px) < 100 - abs(py) * 0.9:
            c.drawCircle(px, py, 1.6, fill(lighter(POWDER, 0.3), 180))
    c.restore()


def press(c, x, ground, s=1.0, t=0.0, k=0.0):
    """hydraulic cocoa press: piston squeezes the mass; yellow cocoa butter runs out to the right,
    a cocoa cake remains (later milled into powder)."""
    c.save(); c.translate(x, ground); c.scale(s, s)
    for lx in (-230, 200):
        cel(c, rrect(lx, -760, 30, 760, 4), STEEL_D, lw=2.6)
    cel(c, rrect(-260, -800, 520, 60, 10), STEEL, lw=3)
    cel(c, rrect(-260, -90, 520, 90, 10), STEEL, lw=3)
    squeeze = ease(_clamp(k))
    py = -740 + 300 * squeeze
    cel(c, rrect(-24, -740, 48, py + 740 - 40, 4), STEEL_L, lw=2.4)
    cel(c, rrect(-170, py - 40, 340, 50, 8), STEEL_D, lw=2.6)
    # chamber with mass getting thinner
    ch = rrect(-170, -440, 340, 350, 12)
    cel(c, ch, "#e8edf1", lw=2.6)
    mass_top = lerp(-420, -200, squeeze)
    c.drawRect(skia.Rect(-160, mass_top, 160, -100), fill(CHOC if squeeze < 0.9 else "#7a4426"))
    c.drawRect(skia.Rect(-160, mass_top, 160, -100), stroke(LINE, 2))
    # butter running out
    if squeeze > 0.15:
        a = _clamp((squeeze - 0.15) * 3)
        fl = skia.Path(); fl.moveTo(170, -150)
        fl.cubicTo(230, -150, 250, -120, 260, -40)
        c.drawPath(fl, stroke(BUTTER, 16, int(255 * a)))
        c.drawPath(fl, stroke("#fff4c4", 5, int(200 * a)))
    c.restore()


def cake(c, x, ground, s=1.0):
    c.save(); c.translate(x, ground); c.scale(s, s)
    plate = ellipse(0, 0, 120, 16)
    cel(c, plate, "#f4f1ec", lw=2.4, rim=False)
    body = rrect(-90, -110, 180, 110, 12)
    cel(c, body, "#5a2e18", lw=2.6, sdist=10)
    c.drawRect(skia.Rect(-90, -64, 90, -50), fill("#e8c27a"))
    icing = catmull([(-96, -110), (-60, -128), (0, -132), (60, -128), (96, -110), (60, -86), (30, -100), (0, -84),
                     (-30, -100), (-60, -86)], tension=0.4)
    cel(c, icing, "#3a1d10", lw=2.4, rim=False)
    c.drawCircle(0, -140, 12, fill("#d8322a"))
    c.drawCircle(0, -140, 12, stroke(LINE, 2))
    c.restore()


def mug(c, x, ground, s=1.0, t=0.0):
    c.save(); c.translate(x, ground); c.scale(s, s)
    c.drawPath(capsule(70, -80, 70, -40, 24), stroke(LINE, 18))
    c.drawPath(capsule(70, -80, 70, -40, 24), stroke("#d8573a", 12))
    body = rrect(-70, -140, 140, 140, 22)
    cel(c, body, "#d8573a", lw=2.6, sdist=10)
    c.drawOval(skia.Rect(-62, -148, 62, -128), fill("#7a4426"))
    c.drawOval(skia.Rect(-62, -148, 62, -128), stroke(LINE, 2.2))
    for j in range(3):
        ph = (t * 0.5 + j / 3) % 1
        p = skia.Path(); p.moveTo(-30 + j * 30, -160)
        for i in range(1, 7):
            p.lineTo(-30 + j * 30 + 8 * math.sin(i * 1.3 + t * 2 + j), -160 - i * 14 - ph * 20)
        c.drawPath(p, stroke("#ffffff", 5, int(200 * (1 - ph))))
    c.restore()


# ------------------------------------------------------------------ ingredients
def sugar_bowl(c, x, y, s=1.0):
    c.save(); c.translate(x, y); c.scale(s, s)
    bowl = catmull([(-100, -20), (100, -20), (70, 60), (-70, 60)], tension=0.3)
    cel(c, bowl, "#9fc8e8", lw=3, sdist=10)
    pile = catmull([(-96, -20), (-40, -60), (0, -70), (40, -60), (96, -20)], closed=False)
    p = skia.Path(pile); p.close()
    c.drawPath(p, fill("#ffffff")); c.drawPath(p, stroke(LINE, 2.4))
    r = random.Random(2)
    for i in range(30):
        c.drawCircle(r.uniform(-80, 80), r.uniform(-55, -24), 2, fill("#dfe6ec"))
    sugar_cube(c, 50, -78, 34, rot=12)
    c.restore()


def milk_powder(c, x, y, s=1.0):
    """plain paper bag of milk powder with a small cow-free drop icon and 'lapte praf'."""
    c.save(); c.translate(x, y); c.scale(s, s)
    bag = poly([(-80, -110), (80, -110), (90, 100), (-90, 100)])
    cel(c, bag, "#f4f1ea", lw=3, sdist=10, shadow="#d8d0c0")
    c.drawPath(poly([(-80, -110), (-60, -140), (60, -140), (80, -110)]), fill("#e4ddd0"))
    c.drawPath(poly([(-80, -110), (-60, -140), (60, -140), (80, -110)]), stroke(LINE, 2.4))
    drop = catmull([(0, -70), (24, -20), (16, 8), (0, 14), (-16, 8), (-24, -20)], tension=0.4)
    cel(c, drop, "#9fd0f0", lw=2.4, rim=False)
    draw_text(c, "lapte", 0, 54, 34, "#2f5f8a", weight=800)
    draw_text(c, "praf", 0, 86, 30, "#2f5f8a", weight=800)
    c.restore()


def sugar_cane(c, x, ground, s=1.0, t=0.0):
    c.save(); c.translate(x, ground); c.scale(s, s)
    for k, (dx, h) in enumerate(((-40, 520), (0, 600), (44, 480))):
        sway = math.sin(t * 1.2 + k) * 6
        for seg in range(int(h / 70)):
            y0 = -seg * 70
            p = capsule(dx + sway * seg / 8, y0, dx + sway * (seg + 1) / 8, y0 - 66, 13)
            cel(c, p, "#a8b84a", lw=2.2, rim=False)
            c.drawLine(dx - 13, y0 - 66, dx + 13, y0 - 66, stroke("#6a7a2a", 3))
        for j in range(3):
            leaf(c, dx + sway, -h + 40 + j * 40, 220, -60 - j * 40 + k * 30, color="#6aa03a", vein=True, width=0.12)
    c.restore()


def sugar_beet(c, x, y, s=1.0):
    c.save(); c.translate(x, y); c.scale(s, s)
    for j in range(5):
        leaf(c, 0, -60, 170, -150 + j * 30, color="#3f8a3a", width=0.36)
    root = catmull([(-60, -60), (60, -60), (50, 20), (12, 110), (0, 160), (-12, 110), (-50, 20)], tension=0.4)
    cel(c, root, "#f2ead8", lw=3, sdist=10, shadow="#d8c8a8")
    for k in range(4):
        c.drawLine(-30 + k * 6, -10 + k * 24, 30 - k * 6, -6 + k * 24, stroke("#d8c8a8", 2))
    c.restore()


def cow(c, x, ground, s=1.0, t=0.0, facing=1):
    """friendly black-and-white cow (simple, natural proportions)."""
    c.save(); c.translate(x, ground); c.scale(s * facing, s)
    for lx in (-110, -70, 70, 110):
        cel(c, rrect(lx - 14, -160, 28, 160, 10), "#f4f1ec", lw=2.4)
        c.drawRect(skia.Rect(lx - 14, -22, lx + 14, 0), fill("#3a3030"))
    body = rrect(-170, -330, 340, 190, 80)
    cel(c, body, "#fbfaf6", lw=3, sdist=18, shadow="#d8d4cc")
    c.save(); c.clipPath(body, doAntiAlias=True)
    for (sx, sy, rx, ry) in ((-90, -280, 60, 40), (40, -220, 70, 46), (120, -300, 40, 30)):
        c.drawOval(skia.Rect(sx - rx, sy - ry, sx + rx, sy + ry), fill("#2a2424"))
    c.restore()
    c.drawPath(body, stroke(LINE, 3))
    udder = ellipse(40, -140, 40, 22)
    cel(c, udder, "#f4b8b0", lw=2.4, rim=False)
    tail = skia.Path(); tail.moveTo(-170, -300)
    sw = math.sin(t * 2) * 14
    tail.cubicTo(-210, -280, -200 + sw, -200, -196 + sw, -170)
    c.drawPath(tail, stroke(LINE, 5))
    head = rrect(150, -420, 130, 150, 50)
    cel(c, head, "#fbfaf6", lw=3, sdist=10, shadow="#d8d4cc")
    c.drawOval(skia.Rect(166, -330, 290, -264), fill("#f4b8b0"))
    c.drawOval(skia.Rect(166, -330, 290, -264), stroke(LINE, 2.6))
    c.drawCircle(206, -296, 6, fill("#7a4a44")); c.drawCircle(250, -296, 6, fill("#7a4a44"))
    for ex in (190, 250):
        c.drawCircle(ex, -376, 9, fill("#2a2424"))
        c.drawCircle(ex + 3, -379, 3, fill("#ffffff"))
    for sx in (-1, 1):
        ear = ellipse(215 + sx * 80, -400, 32, 14)
        cel(c, ear, "#fbfaf6", lw=2.4, rim=False)
        c.drawPath(capsule(215 + sx * 34, -424, 215 + sx * 44, -460, 7), fill("#e8dcc0"))
        c.drawPath(capsule(215 + sx * 34, -424, 215 + sx * 44, -460, 7), stroke(LINE, 2))
    c.restore()


def mix_sliders(c, x, y, levels, labels, cols, appear=1.0):
    """three vertical sliders (how much of each): mixing changes the taste."""
    if appear <= 0:
        return
    c.save(); c.translate(x, y)
    a = int(255 * min(1, appear * 2))
    c.saveLayerAlpha(None, a)
    for i, (lv, lb, col) in enumerate(zip(levels, labels, cols)):
        xx = i * 150
        c.drawRoundRect(skia.Rect(xx - 14, -180, xx + 14, 180), 14, 14, fill("#e8dcc4"))
        c.drawRoundRect(skia.Rect(xx - 14, -180, xx + 14, 180), 14, 14, stroke(LINE, 2.4))
        top = 180 - 360 * lv
        c.drawRoundRect(skia.Rect(xx - 14, top, xx + 14, 180), 14, 14, fill(col))
        c.drawCircle(xx, top, 26, fill("#fff8ea"))
        c.drawCircle(xx, top, 26, stroke(LINE, 3))
        draw_text(c, lb, xx, 240, 34, "#5a3320", weight=800)
    c.restore()
    c.restore()


def percent_bar(c, x, y, w, h, pct, kind="dark", angle=0.0):
    """bar with an invented plain wrapper showing only '…% cacao'."""
    chocolate_bar(c, x, y, w, h, kind=kind, wrapper=False, angle=angle)
    c.save(); c.translate(x, y); c.rotate(angle)
    ww = w * 0.6
    wr = rrect(-w / 2 - 6, -h / 2 - 6, ww, h + 12, 6)
    cel(c, wr, "#f3e3c2", lw=2.6, sdist=6, shadow="#d8bf92")
    c.save(); c.clipPath(wr, doAntiAlias=True)
    band = {"dark": "#3a1d10", "milk": "#8a3a22", "white": "#c8a070"}[kind]
    c.drawRect(skia.Rect(-w / 2 - 6, -h / 2 - 6, -w / 2 - 6 + ww, -h / 2 + h * 0.18), fill(band))
    c.drawRect(skia.Rect(-w / 2 - 6, h / 2 - h * 0.18, -w / 2 - 6 + ww, h / 2 + 6), fill(band))
    c.restore()
    draw_text(c, f"{pct}%", -w / 2 - 6 + ww / 2, h * 0.08, h * 0.36, "#6b2a14", weight=800)
    draw_text(c, "cacao", -w / 2 - 6 + ww / 2, h * 0.3, h * 0.15, "#6b2a14", weight=800)
    c.restore()


# ------------------------------------------------------------------ refining, conching, tempering
def roller_refiner(c, x, ground, s=1.0, t=0.0, run=1.0):
    """five steel rollers stacked diagonally; the brown paste gets thinner as it climbs."""
    c.save(); c.translate(x, ground); c.scale(s, s)
    cel(c, rrect(-320, -200, 640, 200, 16), "#b8c2cc", lw=3, sdist=14)
    for k in range(3):
        c.drawCircle(-220 + k * 220, -100, 22, fill(STEEL_D))
    rolls = [(-200 + i * 100, -280 - i * 80) for i in range(5)]
    for i, (rx, ry) in enumerate(rolls):
        r = 66
        cel(c, ellipse(rx, ry, r, r), STEEL_L, lw=3, sdist=12, rimcol="#ffffff")
        # paste film on the roller, thinner up the stack
        th = 16 - i * 3
        c.drawArc(skia.Rect(rx - r, ry - r, rx + r, ry + r), 200, 140, False, stroke(CHOC, th))
        a = t * (3 + i) * run * (1 if i % 2 == 0 else -1)
        for j in range(3):
            aa = a + j * 2.1
            c.drawLine(rx + math.cos(aa) * 20, ry + math.sin(aa) * 20, rx + math.cos(aa) * 52, ry + math.sin(aa) * 52,
                       stroke(STEEL_D, 3))
        c.drawCircle(rx, ry, 12, fill(STEEL_D))
    # scraper + thin flakes coming off the top roller
    tx, ty = rolls[-1]
    c.drawLine(tx + 60, ty - 30, tx + 150, ty + 40, stroke(STEEL_D, 10))
    for j in range(6):
        ph = (t * 0.8 * run + j / 6) % 1
        c.drawOval(skia.Rect(tx + 120 + ph * 40 - 10, ty + 40 + ph * 160 - 4, tx + 120 + ph * 40 + 10,
                             ty + 40 + ph * 160 + 4), fill("#8a5a32", int(230 * (1 - ph * 0.5))))
    c.restore()


def magnifier(c, x, y, r, draw_inside, k=1.0, label=None):
    """round loupe; draw_inside(c, r) draws centred at (0,0)."""
    if k <= 0:
        return
    s = ease_out_back(min(1, k))
    c.save(); c.translate(x, y); c.scale(s, s)
    c.drawPath(capsule(r * 0.7, r * 0.7, r * 1.35, r * 1.35, r * 0.13), fill("#5a3320"))
    c.drawPath(capsule(r * 0.7, r * 0.7, r * 1.35, r * 1.35, r * 0.13), stroke(LINE, 3))
    c.drawCircle(0, 0, r, fill("#fffaf0"))
    c.save(); c.clipPath(ellipse(0, 0, r, r), doAntiAlias=True)
    draw_inside(c, r)
    c.restore()
    c.drawCircle(0, 0, r, stroke("#8e99a4", r * 0.12))
    c.drawCircle(0, 0, r, stroke(LINE, 3))
    c.drawArc(skia.Rect(-r * 0.75, -r * 0.75, r * 0.75, r * 0.75), 200, 50, False, stroke("#ffffff", 6, 180))
    c.restore()


def clock_icon(c, x, y, r, t, fast=1.0):
    c.drawCircle(x, y, r, fill("#fffaf0"))
    c.drawCircle(x, y, r, stroke(LINE, 4))
    for k in range(12):
        a = k * math.pi / 6
        c.drawLine(x + math.cos(a) * r * 0.8, y + math.sin(a) * r * 0.8, x + math.cos(a) * r * 0.92,
                   y + math.sin(a) * r * 0.92, stroke(LINE, 3))
    a1 = -math.pi / 2 + t * fast * 0.5
    a2 = -math.pi / 2 + t * fast * 6
    c.drawLine(x, y, x + math.cos(a1) * r * 0.5, y + math.sin(a1) * r * 0.5, stroke("#5a3320", 7))
    c.drawLine(x, y, x + math.cos(a2) * r * 0.78, y + math.sin(a2) * r * 0.78, stroke("#c0532a", 4))
    c.drawCircle(x, y, 6, fill(LINE))


def silk_ribbon(c, x, y, w, t, k=1.0, col=CHOC_L):
    if k <= 0:
        return
    n = 40
    top, bot = [], []
    for i in range(n + 1):
        u = i / n
        if u > k:
            break
        xx = x + u * w
        yy = y + math.sin(u * 7 + t * 2) * 30
        th = 26 + 10 * math.sin(u * 5 + t)
        top.append((xx, yy - th / 2))
        bot.append((xx, yy + th / 2))
    if len(top) < 2:
        return
    p = poly(top + list(reversed(bot)))
    c.drawPath(p, grad_paint(lin_grad((x, y - 40), (x, y + 40), [C(lighter(col, 0.35)), C(col), C(darker(col, 0.25))])))
    for i in range(0, len(top) - 1, 3):
        c.drawLine(top[i][0], top[i][1] + 6, top[i + 1][0], top[i + 1][1] + 6, stroke("#ffffff", 3, 120))


def temper_graph(c, x, y, w, h, k, labels=("încălzim", "răcim", "încălzim puțin")):
    """temperature path: up – down – a little up again, drawn progressively."""
    c.save(); c.translate(x, y)
    c.drawRoundRect(skia.Rect(-30, -h - 40, w + 40, 70), 24, 24, fill("#fff8ea", 235))
    c.drawRoundRect(skia.Rect(-30, -h - 40, w + 40, 70), 24, 24, stroke("#c8873f", 4))
    c.drawLine(0, 0, w, 0, stroke(LINE, 3))
    c.drawLine(0, 0, 0, -h, stroke(LINE, 3))
    icon_thermo(c, -2, -h + 40, 40, level=0.7)
    pts = [(0, -h * 0.25), (w * 0.3, -h * 0.9), (w * 0.62, -h * 0.35), (w * 0.85, -h * 0.55), (w, -h * 0.55)]
    path = skia.Path(); path.moveTo(*pts[0])
    for p in pts[1:]:
        path.lineTo(*p)
    m = skia.PathMeasure(path, False); seg = skia.Path()
    m.getSegment(0, m.getLength() * _clamp(k), seg, True)
    c.drawPath(seg, stroke("#e0432f", 10))
    cols = ("#e0432f", "#2f7fc0", "#e07a2f")
    marks = ((w * 0.3, -h * 0.9, 0.3), (w * 0.62, -h * 0.35, 0.62), (w * 0.85, -h * 0.55, 0.85))
    for i, (mx, my, at) in enumerate(marks):
        if k >= at - 0.02:
            c.drawCircle(mx, my, 12, fill(cols[i]))
            c.drawCircle(mx, my, 12, stroke(LINE, 2.4))
            draw_text(c, labels[i], mx, my + (-30 if i != 1 else 56), 34, cols[i], weight=800)
    c.restore()


# ------------------------------------------------------------------ molding, cooling, demolding
def mold_tray(c, x, y, w, fill_k=0.0, t=0.0, shake=0.0, nuts=0.0, bubbles=0.0, n=4, kind="milk", solid=0.0):
    """row of bar-shaped cavities in a clear plastic tray; fill_k fills cavities left→right."""
    col = {"dark": CHOC_D, "milk": CHOC, "white": "#f1e6cf"}[kind]
    dx = math.sin(t * 50) * 5 * shake
    c.save(); c.translate(x + dx, y)
    tray = rrect(0, -60, w, 90, 14)
    c.drawPath(tray, fill("#dfe9ef", 230))
    c.drawPath(tray, stroke(LINE, 3))
    cw = (w - 40) / n
    for i in range(n):
        cx = 20 + i * cw
        cav = rrect(cx + 8, -44, cw - 16, 60, 8)
        c.drawPath(cav, fill("#c4d3dc"))
        f = _clamp(fill_k * n - i)
        if f > 0:
            surf = 16 - 52 * f
            liq = inter(cav, rrect(cx, surf, cw, 80, 0))
            c.drawPath(liq, fill(col))
            if solid > 0:
                for j in range(1, 3):
                    xx = cx + 8 + (cw - 16) * j / 3
                    c.drawLine(xx, -40, xx, 12, stroke(darker(col, 0.3), 2, int(255 * solid)))
            else:
                c.drawLine(cx + 14, surf + 4, cx + cw - 14, surf + 4, stroke(lighter(col, 0.3), 3, 160))
            if nuts > 0 and f > 0.6:
                r = random.Random(i + 7)
                for j in range(int(5 * nuts)):
                    nx = cx + 20 + r.uniform(0, cw - 40)
                    if j % 2 == 0:
                        c.drawOval(skia.Rect(nx - 9, -30 + r.uniform(-4, 6), nx + 9, -16 + r.uniform(-4, 6)), fill("#c89a5a"))
                    else:
                        c.drawOval(skia.Rect(nx - 7, -28, nx + 7, -18), fill("#4a2030"))
            if bubbles > 0:
                for j in range(4):
                    ph = (t * 1.2 + j / 4 + i * 0.3) % 1
                    bx = cx + 20 + (j * 31) % (cw - 40)
                    by = 10 - ph * 50
                    if by > surf:
                        c.drawCircle(bx, by, 4, stroke("#f0d8b8", 2, int(255 * bubbles * (1 - ph))))
        c.drawPath(cav, stroke(darker("#c4d3dc", 0.2), 2))
    c.restore()


def pour_nozzle(c, x, y, t, flow=1.0, col=CHOC):
    cel(c, rrect(x - 70, y - 140, 140, 100, 16), STEEL, lw=3)
    cel(c, poly([(x - 30, y - 40), (x + 30, y - 40), (x + 12, y), (x - 12, y)]), STEEL_D, lw=2.6)
    if flow > 0:
        p = skia.Path(); p.moveTo(x, y)
        for i in range(1, 8):
            p.lineTo(x + math.sin(t * 9 + i) * 2, y + i * 14)
        c.drawPath(p, stroke(col, 14 * flow))
        c.drawPath(p, stroke(lighter(col, 0.35), 4 * flow, 170))


def cooling_tunnel(c, x, y, w, h, t, k=1.0):
    """blue-white insulated tunnel over the belt; frosty glow and snowflakes inside the window."""
    c.save(); c.translate(x, y)
    body = rrect(0, -h, w, h, 30)
    cel(c, body, "#e8f2fa", lw=3, sdist=16, shadow="#b8cde0")
    win = rrect(40, -h + 40, w - 80, h - 110, 20)
    c.drawPath(win, grad_paint(lin_grad((0, -h), (0, 0), ["#bfe3fa", "#7fbfe8"])))
    c.save(); c.clipPath(win, doAntiAlias=True)
    for i in range(26):
        ph = (t * 0.4 + i / 26) % 1
        sx = 40 + ((i * 97) % (w - 80))
        sy = -h + 40 + ph * (h - 110)
        icon_snowflake(c, sx, sy, 10 + (i % 3) * 4, col="#ffffff", a=int(220 * k), rot=t + i)
    c.restore()
    c.drawPath(win, stroke(LINE, 3))
    for i in range(3):
        c.drawRect(skia.Rect(-14, -h + 20 + i * 50, 0, -h + 50 + i * 50), fill("#9ab8d0"))
    # entrance flaps
    for i in range(6):
        c.drawLine(w + 4 + i * 6, -60, w + 4 + i * 6, 0, stroke("#cfe0ec", 5))
    c.restore()


def demold(c, x, y, w, k, n=4, kind="milk"):
    """tray turns over (k 0→0.5) and the bars drop out onto the belt (k 0.5→1)."""
    flip = ease(_clamp(k * 2))
    drop = ease(_clamp(k * 2 - 1))
    c.save(); c.translate(x + w / 2, y - 140 * math.sin(flip * math.pi))
    c.scale(1, math.cos(flip * math.pi) if abs(math.cos(flip * math.pi)) > 0.08 else 0.08)
    tray = rrect(-w / 2, -60, w, 90, 14)
    c.drawPath(tray, fill("#dfe9ef", 230)); c.drawPath(tray, stroke(LINE, 3))
    cw = (w - 40) / n
    if drop < 0.05:
        for i in range(n):
            cx = -w / 2 + 20 + i * cw
            c.drawRoundRect(skia.Rect(cx + 8, -44, cx + cw - 8, 16), 8, 8, fill({"dark": CHOC_D, "milk": CHOC}[kind]))
    c.restore()
    if flip >= 0.98:
        for i in range(n):
            cx = x + 20 + i * cw + cw / 2
            yy = lerp(y - 140 * 0 + 10, y + 120, drop)
            chocolate_bar(c, cx, yy, cw - 16, 60, kind=kind, wrapper=False)


# ------------------------------------------------------------------ packaging
def wrapped_bar(c, x, y, w, h, angle=0.0, label=True):
    """the film's own neutral wrapper (same as Andrei's bar)."""
    chocolate_bar(c, x, y, w, h, kind="milk", wrapper=False, angle=angle)
    c.save(); c.translate(x, y); c.rotate(angle)
    wr = rrect(-w / 2 - 4, -h / 2 - 4, w + 8, h + 8, 8)
    cel(c, wr, "#f3e3c2", lw=2.6, sdist=6, shadow="#d8bf92")
    c.save(); c.clipPath(wr, doAntiAlias=True)
    c.drawRect(skia.Rect(-w / 2 - 4, -h / 2 - 4, w / 2 + 4, -h / 2 + h * 0.16), fill("#8a3a22"))
    c.drawRect(skia.Rect(-w / 2 - 4, h / 2 - h * 0.16, w / 2 + 4, h / 2 + 4), fill("#8a3a22"))
    c.restore()
    if label:
        draw_text(c, "CIOCOLATĂ", -w * 0.12, h * 0.06, h * 0.2, "#6b2a14", weight=800)
        cocoa_pod(c, w * 0.32, 0, h * 0.42, angle=-90, color="orange", lw=1.4, stalk=False)
    c.restore()


def label_sticker(c, x, y, s=1.0, k=1.0):
    """little ingredients label stuck on the back."""
    if k <= 0:
        return
    sc = ease_out_back(min(1, k))
    c.save(); c.translate(x, y); c.scale(s * sc, s * sc)
    body = rrect(-120, -80, 240, 160, 12)
    cel(c, body, "#ffffff", lw=2.6, sdist=6, shadow="#dde2e6")
    draw_text(c, "Ingrediente:", -100, -40, 30, "#6b2a14", weight=800, align="left")
    for i, ln in enumerate((0.8, 0.6, 0.7)):
        c.drawLine(-100, -6 + i * 26, -100 + 200 * ln, -6 + i * 26, stroke("#b8a080", 6))
    c.restore()


def carton(c, x, ground, w, h, open_=0.0, label=None):
    """plain cardboard shipping box; open_ 1 → flaps up, 0 → closed and taped."""
    c.save(); c.translate(x, ground)
    body = rrect(-w / 2, -h, w, h, 6)
    cel(c, body, "#c89a5a", lw=3, sdist=12, shadow="#a87a3a")
    if open_ > 0.02:
        for sd in (-1, 1):
            a = open_ * 110
            c.save(); c.translate(sd * w / 2, -h); c.rotate(-sd * a)
            fl = rrect(-w / 2 if sd > 0 else 0, -h * 0.28, w / 2, h * 0.28, 4)
            cel(c, fl, "#d8aa6a", lw=2.6, rim=False)
            c.restore()
    else:
        c.drawRect(skia.Rect(-26, -h, 26, -h + h * 0.4), fill("#e8d0a0", 220))
        c.drawLine(-w / 2, -h, w / 2, -h, stroke(LINE, 3))
    if label:
        c.drawRoundRect(skia.Rect(-w * 0.3, -h * 0.55, w * 0.3, -h * 0.25), 6, 6, fill("#fff8ea"))
        c.drawRoundRect(skia.Rect(-w * 0.3, -h * 0.55, w * 0.3, -h * 0.25), 6, 6, stroke(LINE, 2))
        draw_text(c, label, 0, -h * 0.34, h * 0.13, "#6b2a14", weight=800)
    c.restore()


def shop(c, x, ground, s=1.0, awning="#c0532a"):
    """small generic grocery shop front (no brand): awning, window with chocolate bars."""
    c.save(); c.translate(x, ground); c.scale(s, s)
    wall = rrect(-200, -420, 400, 420, 6)
    cel(c, wall, "#f4ead6", lw=3, sdist=12)
    for k in range(6):
        col = awning if k % 2 == 0 else "#fff8ea"
        c.drawPath(poly([(-220 + k * 73, -430), (-220 + (k + 1) * 73, -430), (-220 + (k + 1) * 73, -360),
                         (-220 + k * 73, -360)]), fill(col))
    c.drawPath(rrect(-220, -430, 440, 70, 4), stroke(LINE, 3))
    win = rrect(-170, -320, 200, 200, 8)
    c.drawPath(win, fill("#cfe4f2")); c.drawPath(win, stroke(LINE, 3))
    for i in range(3):
        wrapped_bar(c, -70, -280 + i * 60, 150, 44, label=False)
    d = rrect(60, -300, 110, 300, 8)
    cel(c, d, "#8a5a32", lw=3)
    c.restore()
