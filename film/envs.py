"""The five worlds, painted in layers (far -> near) for parallax. Each env draws onto a full 1920x1080 frame.

cam: dict(x=horizontal camera offset in px at depth 1, zoom=1.0). Layers move by depth factor.
"""
import math, random
import numpy as np
import skia
from .gfx import (W, H, C, mix, darker, lighter, catmull, poly, ellipse, rrect, capsule, union, inter, diff, fill,
                  stroke, cel, flat, lin_grad, rad_grad, grad_paint, blurred, textured, noise_paint, soft_light,
                  vignette, LINE, draw_text)
from .props import (cocoa_tree, cocoa_pod, banana_plant, palm_tree, mountain, cloud, house, fruit, leaf,
                    chocolate_bar, snowflakes, cocoa_flower)
from .world import draw_globe, draw_flag, WorldMap


def to_screen(cam, depth, x, y):
    """position of a layer point on screen (for labels and pointers drawn without the layer transform)."""
    z = cam.get("zoom", 1.0)
    zz = 1 + (z - 1) * depth
    return (W / 2 + (x - W / 2 - cam.get("x", 0) * depth) * zz,
            H * 0.62 + (y - H * 0.62 - cam.get("y", 0) * depth) * zz)


def layer(canvas, cam, depth):
    """push a parallax transform for a layer at `depth` (0 = sky, 1 = character plane, >1 foreground)."""
    canvas.save()
    z = cam.get("zoom", 1.0)
    zz = 1 + (z - 1) * depth
    canvas.translate(W / 2, H * 0.62)
    canvas.scale(zz, zz)
    canvas.translate(-W / 2 - cam.get("x", 0) * depth, -H * 0.62 - cam.get("y", 0) * depth)


def sky(canvas, top, mid, bottom, y1=H):
    canvas.drawRect(skia.Rect(-400, -400, W + 400, y1), grad_paint(lin_grad((0, -100), (0, y1), [top, mid, bottom],
                                                                           [0, 0.55, 1])))


# =================================================================== ROMANIA
def romania_room(canvas, t=0.0, cam=None, lamp=1.0):
    cam = cam or {}
    # --- outside the window (deep)
    WX0, WY0, WX1, WY1 = 170, 110, 930, 700
    layer(canvas, cam, 0.25)
    canvas.save()
    sky(canvas, "#2a4a7a", "#5d84b5", "#a9c4e0", WY1 + 300)
    canvas.drawCircle(780, 230, 120, blurred("#e8f0ff", 60, 80))
    # distant hills + blocks
    mountain(canvas, [(100, 520), (300, 470), (520, 500), (760, 455), (1000, 505)], "#7f9fc8", haze=0.4, sky="#a9c4e0",
             snow_line=380, seed=2)
    rnd = random.Random(7)
    for i in range(7):  # apartment blocks far away, lit windows
        bx = 160 + i * 115 + rnd.uniform(-20, 20)
        bh = rnd.uniform(110, 190)
        canvas.drawRect(skia.Rect(bx, 560 - bh, bx + 80, 600), fill("#7d93b6"))
        canvas.drawRect(skia.Rect(bx, 560 - bh - 6, bx + 80, 560 - bh), fill("#eef4fb"))
        for r_ in range(int(bh / 26)):
            for c_ in range(4):
                if rnd.random() < 0.45:
                    canvas.drawRect(skia.Rect(bx + 8 + c_ * 18, 568 - bh + r_ * 26, bx + 18 + c_ * 18, 580 - bh + r_ * 26),
                                    fill("#ffd98a", 220))
    # snowy ground + houses with snowy roofs
    canvas.drawPath(catmull([(-300, 650), (100, 640), (400, 590), (700, 615), (1000, 580), (1400, 620), (1400, 1100),
                             (-300, 1100)]), fill("#e9f1fa"))
    for i, (hx, hw) in enumerate(((210, 120), (380, 150), (600, 130), (780, 120))):
        house(canvas, hx, 660 + (i % 2) * 10, hw, hw * 0.7, wall=["#e8d7c0", "#d6e0ea", "#f0e2c8", "#e2d0c2"][i],
              roof="#8a4a3a", snow=True, lw=2)
        # chimney smoke
        for k in range(5):
            sx = hx + hw * 0.75 + math.sin(t * 0.7 + k) * 8 + k * 6
            sy = 560 - k * 28 - (t * 12) % 28
            canvas.drawCircle(sx, sy, 10 + k * 4, blurred("#dfe8f3", 6, 120 - k * 20))
    for fx in (150, 520, 900):  # snowy fir trees
        for k in range(4):
            w_ = 70 - k * 14
            yy = 700 - k * 34
            tri = poly([(fx - w_, yy), (fx, yy - 60), (fx + w_, yy)])
            canvas.drawPath(tri, fill("#2f5a4a"))
            canvas.drawPath(poly([(fx - w_ * 0.8, yy - 8), (fx, yy - 58), (fx + w_ * 0.6, yy - 12)]), fill("#f4f8fc", 220))
    snowflakes(canvas, t, (WX0 - 200, WY0 - 200, WX1 + 200, WY1 + 200), n=220, seed=3, size=(2, 5), speed=55)
    canvas.restore()
    canvas.restore()
    # --- room (character plane)
    layer(canvas, cam, 1.0)
    # wall with soft pattern (with a hole for the window)
    hole = rrect(WX0, WY0, WX1 - WX0, WY1 - WY0, 4)
    wall = diff(rrect(-300, -300, W + 600, 1160, 0), hole)
    canvas.drawPath(wall, grad_paint(lin_grad((0, 0), (0, 860), ["#f2e0c6", "#e6cba6"])))
    canvas.save()
    canvas.clipPath(wall, doAntiAlias=True)
    for yy in range(-40, 860, 70):
        for xx in range(-300, W + 300, 70):
            ox = 35 if (yy // 70) % 2 else 0
            canvas.drawCircle(xx + ox, yy, 5, fill("#d9b98e", 120))
            canvas.drawCircle(xx + ox, yy, 2, fill("#c8873f", 120))
    canvas.drawPaint(noise_paint(0.01, 3, 4, 0.12, blend=skia.BlendMode.kMultiply))
    canvas.restore()
    # wainscot
    canvas.drawRect(skia.Rect(-300, 720, W + 300, 860), fill("#c99b6a"))
    canvas.drawRect(skia.Rect(-300, 716, W + 300, 728), fill("#a87a4a"))
    # window frame + frost
    fr = rrect(WX0 - 26, WY0 - 26, WX1 - WX0 + 52, WY1 - WY0 + 52, 10)
    hole = rrect(WX0, WY0, WX1 - WX0, WY1 - WY0, 4)
    cel(canvas, diff(fr, hole), "#f8f4ec", lw=3, sdist=10)
    canvas.drawRect(skia.Rect((WX0 + WX1) / 2 - 9, WY0, (WX0 + WX1) / 2 + 9, WY1), fill("#f8f4ec"))
    canvas.drawRect(skia.Rect((WX0 + WX1) / 2 - 9, WY0, (WX0 + WX1) / 2 + 9, WY1), stroke(LINE, 2.4))
    canvas.drawRect(skia.Rect(WX0, (WY0 + WY1) / 2 - 8, WX1, (WY0 + WY1) / 2 + 8), fill("#f8f4ec"))
    canvas.drawRect(skia.Rect(WX0, (WY0 + WY1) / 2 - 8, WX1, (WY0 + WY1) / 2 + 8), stroke(LINE, 2.4))
    canvas.save()
    canvas.clipPath(hole, doAntiAlias=True)
    for (fx, fy) in ((WX0, WY1), (WX1, WY1), (WX0, WY0)):
        canvas.drawCircle(fx, fy, 120, grad_paint(rad_grad((fx, fy), 120, [C("#ffffff", 170), C("#ffffff", 0)])))
    canvas.restore()
    # sill + radiator
    cel(canvas, rrect(WX0 - 50, WY1 + 20, WX1 - WX0 + 100, 26, 6), "#f8f4ec", lw=2.6)
    rad = rrect(WX0 + 60, WY1 + 70, WX1 - WX0 - 120, 120, 10)
    cel(canvas, rad, "#eeeae2", lw=2.6)
    for k in range(14):
        xx = WX0 + 80 + k * (WX1 - WX0 - 160) / 13
        canvas.drawLine(xx, WY1 + 80, xx, WY1 + 180, stroke("#c9c4ba", 4))
    # curtains (warm, with folk-pattern border)
    for side in (-1, 1):
        cx_ = WX0 - 40 if side < 0 else WX1 + 40
        cur = catmull([(cx_ - 70, 60), (cx_ + 70, 60), (cx_ + 50 + side * 10, 400), (cx_ + 80, 760), (cx_ - 60, 760),
                       (cx_ - 40, 400)], tension=0.4)
        cel(canvas, cur, "#b8453a", lw=3, sdist=18)
        canvas.save(); canvas.clipPath(cur, doAntiAlias=True)
        for k in range(-3, 4):
            canvas.drawLine(cx_ + k * 24, 60, cx_ + k * 26 + 10, 760, stroke("#9a3228", 3))
        for yy in range(700, 760, 18):
            for xx in range(int(cx_ - 80), int(cx_ + 90), 18):
                canvas.drawPath(poly([(xx, yy), (xx + 9, yy - 9), (xx + 18, yy), (xx + 9, yy + 9)]), fill("#f2d06a"))
        canvas.restore()
    canvas.drawRect(skia.Rect(WX0 - 140, 40, WX1 + 140, 62), fill("#7a4a2a"))
    # world map on the wall (right)
    mx, my, mw, mh = 1080, 120, 560, 320
    canvas.drawRect(skia.Rect(mx - 14, my - 14, mx + mw + 14, my + mh + 14), blurred("#000000", 10, 80))
    m = WorldMap(mx, my, mw, mh)
    m.draw(canvas, (10, 15, 1.0))
    canvas.drawCircle(mx + 6, my + 6, 8, fill("#d33a2c")); canvas.drawCircle(mx + mw - 6, my + 6, 8, fill("#2f6fc4"))
    # shelf with books
    cel(canvas, rrect(1700, 300, 260, 22, 4), "#8a5a32", lw=2.4)
    rnd = random.Random(3)
    bx = 1710
    for k in range(7):
        bw = rnd.uniform(22, 34)
        bh = rnd.uniform(90, 130)
        col = ["#c8473a", "#2f6fa8", "#e8b84a", "#4f8a5a", "#8a4ab0", "#d8742a", "#3a5a8a"][k]
        cel(canvas, rrect(bx, 300 - bh, bw, bh, 3), col, lw=2, rim=False)
        bx += bw + 3
    # floor + rug
    canvas.drawRect(skia.Rect(-300, 860, W + 300, H + 300), grad_paint(lin_grad((0, 860), (0, H), ["#b07a4a", "#8a5a32"])))
    for k in range(-6, 30):
        x_ = k * 110
        canvas.drawLine(x_, 860, x_ - 180, H + 200, stroke("#7a4a28", 2.4, 160))
    rug = ellipse(980, 990, 640, 110)
    cel(canvas, rug, "#a83a32", lw=3, rim=False, sdist=14)
    canvas.save(); canvas.clipPath(rug, doAntiAlias=True)
    for ring, col in ((0.82, "#f2d06a"), (0.65, "#2f5a8a"), (0.45, "#f8efe0")):
        canvas.drawOval(skia.Rect(980 - 640 * ring, 990 - 110 * ring, 980 + 640 * ring, 990 + 110 * ring), stroke(col, 8))
    canvas.restore()
    # cool window light spill on the floor
    spill = poly([(WX0 + 40, 860), (WX1 - 40, 860), (WX1 + 260, H + 60), (WX0 + 60, H + 60)])
    p = fill("#cfe2ff", 34)
    p.setBlendMode(skia.BlendMode.kScreen)
    p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 40))
    canvas.drawPath(spill, p)
    canvas.restore()


def romania_desk(canvas, t=0.0, cam=None, globe_lon=20, globe_equator=0.0, tropics=0.0, lamp=1.0, show_globe=True,
                 highlight=()):
    """foreground desk with lamp, globe, books (drawn after characters if overlapping)."""
    cam = cam or {}
    layer(canvas, cam, 1.0)
    dx, dy = 1300, 760
    top = rrect(dx, dy, 600, 34, 8)
    for lx in (dx + 30, dx + 540):
        cel(canvas, rrect(lx, dy + 30, 30, 260, 6), "#7a4a26", lw=2.6)
    cel(canvas, top, "#9a6232", lw=3, sdist=10)
    # lamp
    cel(canvas, rrect(dx + 470, dy - 18, 90, 20, 8), "#3a5a6a", lw=2.4)
    canvas.drawLine(dx + 515, dy - 10, dx + 455, dy - 190, stroke(LINE, 12))
    canvas.drawLine(dx + 515, dy - 10, dx + 455, dy - 190, stroke("#4a6a7a", 8))
    shade = poly([(dx + 400, dy - 160), (dx + 500, dy - 230), (dx + 545, dy - 170), (dx + 470, dy - 110)])
    cel(canvas, shade, "#3f6f80", lw=2.6)
    if lamp > 0:
        soft_light(canvas, dx + 450, dy - 110, 420, "#ffd38a", int(120 * lamp))
        glow = poly([(dx + 400, dy - 150), (dx + 470, dy - 110), (dx + 520, dy), (dx + 200, dy)])
        gp = fill("#ffe3a8", int(70 * lamp))
        gp.setBlendMode(skia.BlendMode.kScreen)
        gp.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 20))
        canvas.drawPath(glow, gp)
    # books + journal
    for k, col in enumerate(("#2f6fa8", "#e8b84a", "#c8473a")):
        cel(canvas, rrect(dx + 40, dy - 22 - k * 20, 170 - k * 12, 20, 3), col, lw=2, rim=False)
    cel(canvas, rrect(dx + 230, dy - 14, 120, 16, 3), "#7a4a26", lw=2.2, rim=False)  # travel journal (brown)
    if show_globe:
        draw_globe(canvas, dx + 300, dy - 170, 105, lon0=globe_lon, lat0=18, equator=globe_equator, tropics=tropics,
                   t=t, highlight=highlight)
    canvas.restore()


# =================================================================== GHANA
def ghana_street(canvas, t=0.0, cam=None, flag=True):
    cam = cam or {}
    layer(canvas, cam, 0.0)
    sky(canvas, "#6fb2e0", "#bfe0f0", "#fbe6b0")
    canvas.drawCircle(1560, 170, 90, fill("#fff6d0"))
    soft_light(canvas, 1560, 170, 520, "#ffe9a0", 130)
    for (x, y, s) in ((300, 150, 120), (820, 110, 90), (1200, 230, 70)):
        cloud(canvas, x + t * 6 % 2000, y, s, a=220, shade="#f3dcc0")
    canvas.restore()
    # ocean + skyline (far)
    layer(canvas, cam, 0.2)
    canvas.drawRect(skia.Rect(-300, 560, 700, 640), grad_paint(lin_grad((0, 560), (0, 640), ["#4aa3c8", "#2f86b0"])))
    for k in range(12):
        xx = -200 + k * 80 + (t * 20) % 80
        canvas.drawLine(xx, 590 + (k % 3) * 14, xx + 40, 590 + (k % 3) * 14, stroke("#ffffff", 2, 150))
    rnd = random.Random(11)
    x = 560
    while x < 2200:  # modern towers, hazy
        bw = rnd.uniform(70, 140)
        bh = rnd.uniform(160, 380)
        col = rnd.choice(["#9ab6c8", "#b8c6cf", "#a9b8a8", "#c9b8a2", "#8eb0c4"])
        col = mix(col, "#f2e6c8", 0.35)
        canvas.drawRect(skia.Rect(x, 600 - bh, x + bw, 640), fill(col))
        for r_ in range(int(bh / 22)):
            canvas.drawLine(x + 6, 610 - bh + r_ * 22, x + bw - 6, 610 - bh + r_ * 22, stroke(lighter(col, 0.3), 3))
        if rnd.random() < 0.35:  # rounded glass tower
            canvas.drawOval(skia.Rect(x, 590 - bh, x + bw, 620 - bh), fill(lighter(col, 0.15)))
        x += bw + rnd.uniform(10, 50)
    canvas.drawRect(skia.Rect(-300, 600, W + 400, 680), fill("#e8cfa0", 170))
    canvas.restore()
    # mid: palms, colourful low buildings, market
    layer(canvas, cam, 0.55)
    for i, (bx, bw, bh, col) in enumerate(((-60, 300, 230, "#f2b24a"), (250, 260, 280, "#e86a4a"),
                                            (520, 330, 210, "#5aa8a0"), (860, 280, 260, "#f6e0a8"),
                                            (1150, 300, 240, "#c8a6e0"), (1460, 320, 220, "#f08a5a"),
                                            (1790, 300, 270, "#8ac06a"))):
        b = rrect(bx, 760 - bh, bw, bh + 40, 4)
        cel(canvas, b, col, lw=2.4, sdist=10)
        canvas.drawRect(skia.Rect(bx - 8, 760 - bh - 14, bx + bw + 8, 760 - bh + 4), fill(darker(col, 0.3)))
        for k in range(3):
            wx = bx + 30 + k * (bw - 60) / 2.5
            canvas.drawRect(skia.Rect(wx, 760 - bh + 40, wx + 44, 760 - bh + 100), fill("#3a4a5a"))
            canvas.drawRect(skia.Rect(wx, 760 - bh + 40, wx + 44, 760 - bh + 100), stroke(LINE, 2))
            canvas.drawLine(wx - 4, 760 - bh + 104, wx + 48, 760 - bh + 104, stroke("#f8f0e0", 5))
    for px in (150, 700, 1330, 1900):
        palm_tree(canvas, px, 800, 470, lean=0.12 if px % 2 else -0.1, seed=px)
    canvas.restore()
    # market stalls (depth 0.8)
    layer(canvas, cam, 0.8)
    canvas.drawRect(skia.Rect(-300, 780, W + 400, H + 300), grad_paint(lin_grad((0, 780), (0, H), ["#d8925a", "#b86a3a"])))
    canvas.drawPaint(noise_paint(0.02, 3, 8, 0.0))
    stalls = ((40, "#e84a3a", "#f8e8c0"), (520, "#2f8ac8", "#f8e8c0"), (1380, "#3fa86a", "#f8e8c0"))
    for sx, c1, c2 in stalls:
        # umbrella / awning
        aw = poly([(sx - 20, 640), (sx + 380, 640), (sx + 420, 700), (sx - 60, 700)])
        canvas.drawPath(aw, fill(c1))
        canvas.save(); canvas.clipPath(aw, doAntiAlias=True)
        for k in range(0, 500, 60):
            canvas.drawRect(skia.Rect(sx - 60 + k, 630, sx - 30 + k, 710), fill(c2))
        canvas.restore()
        canvas.drawPath(aw, stroke(LINE, 2.6))
        for px in (sx, sx + 360):
            canvas.drawLine(px, 700, px, 880, stroke(LINE, 9)); canvas.drawLine(px, 700, px, 880, stroke("#8a5a32", 6))
        table = rrect(sx - 30, 820, 420, 30, 4)
        cel(canvas, table, "#9a6232", lw=2.4)
        cel(canvas, rrect(sx - 20, 848, 400, 80, 4), "#7a4a26", lw=2.4, rim=False)
        # fruit pyramids: mango, papaya, bananas, pineapple
        kinds = ["mango", "papaya", "banana", "pineapple"]
        for k, kind in enumerate(kinds):
            fx = sx + 20 + k * 95
            for row in range(3):
                for col_ in range(3 - row):
                    fruit(canvas, kind, fx + col_ * 24 + row * 12 - 20, 800 - row * 24, 16 if kind != "pineapple" else 18)
    canvas.restore()
    if flag:
        layer(canvas, cam, 0.7)
        draw_flag(canvas, "GH", 1480, 360, 230, t=t, pole_h=440)
        canvas.restore()
    # warm sun grade
    soft_light(canvas, 1560, 170, 1400, "#ffcf7a", 40)


def crowd(canvas, t, cam, n=7, seed=4, y=880, scale=0.6, palette="ghana", depth=0.8, walk=True, region=(-100, 2100)):
    """passers-by using the character rig (consistent style, modern everyday clothes, no caricatures)."""
    from .characters import Extra
    from .puppet import Pose
    layer(canvas, cam, depth)
    rnd = random.Random(seed)
    people = []
    for i in range(n):
        adult = rnd.random() < 0.7
        e = Extra(seed=seed * 100 + i, adult=adult, palette=palette)
        d = rnd.choice((-1, 1))
        sp = rnd.uniform(25, 45) if walk else 0
        x = (rnd.uniform(*region) + t * d * sp - region[0]) % (region[1] - region[0] + 300) + region[0] - 150
        yy = y + rnd.uniform(-15, 15)
        people.append((yy, x, e, d))
    people.sort(key=lambda p: p[0])
    for yy, x, e, d in people:
        ph = t * 5 + x * 0.01
        st = math.sin(ph) if walk else 0
        pose = Pose(turn=0.7 * d if walk else rnd.uniform(-0.5, 0.5), stride=st * 0.8, bob=-abs(math.cos(ph)) * 4,
                    armL=(8 + st * 12, 12), armR=(8 - st * 12, 12), smile=0.4)
        canvas.saveLayerAlpha(None, 235)
        e.draw(canvas, x, yy, scale * (1.0 if e.adult else 1.1), pose)
        canvas.restore()
    canvas.restore()


def ghana_school(canvas, t=0.0, cam=None):
    cam = cam or {}
    layer(canvas, cam, 0.0)
    sky(canvas, "#6fb2e0", "#bfe0f0", "#fbe6b0")
    soft_light(canvas, 1600, 150, 500, "#ffe9a0", 120)
    canvas.restore()
    layer(canvas, cam, 0.4)
    for px in (100, 1800):
        palm_tree(canvas, px, 700, 420, seed=px)
    canvas.restore()
    layer(canvas, cam, 0.6)
    # single-storey school building with veranda (cream walls, brown trims)
    b = rrect(200, 360, 1500, 340, 6)
    cel(canvas, b, "#f4e6c8", lw=3, sdist=12)
    roof = poly([(160, 370), (1740, 370), (1680, 300), (220, 300)])
    cel(canvas, roof, "#8a4a2a", lw=3)
    for k in range(9):
        x = 260 + k * 170
        canvas.drawRect(skia.Rect(x, 420, x + 110, 560), fill("#5a7a8a"))
        canvas.drawRect(skia.Rect(x, 420, x + 110, 560), stroke(LINE, 2.4))
        canvas.drawLine(x + 55, 420, x + 55, 560, stroke("#f4e6c8", 4))
        cel(canvas, rrect(x - 20, 600, 14, 100, 3), "#7a4a26", lw=2)
    canvas.drawRect(skia.Rect(200, 590, 1700, 604), fill("#7a4a26"))
    canvas.restore()
    layer(canvas, cam, 0.85)
    canvas.drawRect(skia.Rect(-300, 700, W + 300, H + 300), grad_paint(lin_grad((0, 700), (0, H), ["#d89a5a", "#b8763e"])))
    canvas.restore()


# =================================================================== ECUADOR
def ecuador_andes(canvas, t=0.0, cam=None):
    cam = cam or {}
    layer(canvas, cam, 0.0)
    sky(canvas, "#2f6fb8", "#7fb4e4", "#d8ecf6")
    for (x, y, s) in ((260, 160, 110), (700, 90, 80), (1500, 140, 120)):
        cloud(canvas, x + (t * 5) % 2200, y, s, a=230)
    canvas.restore()
    layer(canvas, cam, 0.12)
    # Chimborazo: broad, heavily glaciated (left-center); Cotopaxi: symmetrical cone (right, smaller)
    mountain(canvas, [(250, 620), (520, 420), (700, 300), (820, 262), (930, 270), (1050, 330), (1250, 480), (1450, 620)],
             "#6f86a8", snow_line=410, haze=0.3, sky="#d8ecf6", seed=4, ridges=True)
    mountain(canvas, [(1300, 640), (1530, 460), (1600, 395), (1640, 392), (1720, 460), (1950, 640)], "#6a7f9c",
             snow_line=470, haze=0.42, sky="#d8ecf6", seed=6, ridges=True)
    canvas.restore()
    layer(canvas, cam, 0.3)
    mountain(canvas, [(-300, 640), (100, 560), (400, 610), (700, 540), (1000, 600), (1300, 545), (1700, 600), (2200, 560)],
             "#5f8a5a", haze=0.25, sky="#d8ecf6", seed=8, ridges=True)
    # patchwork fields
    rnd = random.Random(5)
    for k in range(40):
        x = rnd.uniform(-200, 2100)
        y = rnd.uniform(600, 690)
        col = rnd.choice(["#7fae5a", "#a8c46a", "#c8b86a", "#6f9a4a", "#9ab85a"])
        q = poly([(x, y), (x + 120, y - 10), (x + 130, y + 30), (x + 10, y + 40)])
        canvas.drawPath(q, fill(mix(col, "#d8ecf6", 0.25)))
    canvas.restore()
    # Quito on the slopes: white houses, terracotta roofs, church towers
    layer(canvas, cam, 0.5)
    mountain(canvas, [(-300, 720), (200, 640), (600, 690), (1000, 650), (1400, 700), (2200, 660)], "#4f7a45",
             haze=0.1, sky="#d8ecf6", seed=9)
    rnd = random.Random(2)
    for k in range(120):
        x = rnd.uniform(380, 1500)
        y = 690 + rnd.uniform(-30, 70) + abs(x - 940) * -0.04
        w_ = rnd.uniform(26, 44)
        canvas.drawRect(skia.Rect(x, y - w_ * 0.5, x + w_, y), fill(rnd.choice(["#f6f2ea", "#f1e4cf", "#eae6df", "#f6e6c8"])))
        canvas.drawPath(poly([(x - 3, y - w_ * 0.5), (x + w_ / 2, y - w_ * 0.8), (x + w_ + 3, y - w_ * 0.5)]),
                        fill(rnd.choice(["#c0603a", "#b05030", "#c8743f"])))
    for cx_, cy_ in ((760, 676), (1180, 668)):  # small white church towers among the houses
        canvas.drawRect(skia.Rect(cx_, cy_ - 52, cx_ + 14, cy_), fill("#f8f6f0"))
        canvas.drawRect(skia.Rect(cx_ + 3, cy_ - 44, cx_ + 11, cy_ - 36), fill("#7a8a96"))
        canvas.drawPath(poly([(cx_ - 2, cy_ - 52), (cx_ + 7, cy_ - 70), (cx_ + 16, cy_ - 52)]), fill("#3f6f8a"))
        canvas.drawRect(skia.Rect(cx_ + 14, cy_ - 26, cx_ + 46, cy_), fill("#f1ece2"))
    canvas.restore()
    # foreground meadow
    layer(canvas, cam, 0.9)
    ground = catmull([(-300, 820), (300, 790), (900, 810), (1500, 780), (2200, 810), (2200, 1400), (-300, 1400)])
    canvas.drawPath(ground, grad_paint(lin_grad((0, 780), (0, H), ["#7fb04a", "#4f8a3a"])))
    canvas.save(); canvas.clipPath(ground, doAntiAlias=True)
    canvas.drawPaint(noise_paint(0.03, 3, 12, 0.22, blend=skia.BlendMode.kMultiply))
    rnd = random.Random(8)
    for k in range(260):
        x = rnd.uniform(-300, 2200)
        y = rnd.uniform(800, 1100)
        canvas.drawLine(x, y, x + rnd.uniform(-6, 6), y - rnd.uniform(10, 26), stroke(rnd.choice(["#9ac85a", "#3f7a2a"]), 2.4))
    for k in range(40):
        x = rnd.uniform(-200, 2100)
        y = rnd.uniform(830, 1060)
        col = rnd.choice(["#f2d23a", "#e8642a", "#f8f0f8", "#c84a8a"])
        for j in range(5):
            a = j * 1.256
            canvas.drawCircle(x + math.cos(a) * 5, y + math.sin(a) * 5, 4, fill(col))
        canvas.drawCircle(x, y, 3, fill("#8a5a2a"))
    canvas.restore()
    canvas.restore()


def hummingbird(canvas, x, y, s, t, facing=1):
    canvas.save()
    canvas.translate(x, y)
    canvas.scale(s * facing, s)
    wing = math.sin(t * 60) * 0.9
    body = catmull([(-40, 0), (-10, -14), (30, -8), (40, 0), (20, 12), (-20, 10)])
    cel(canvas, body, "#2f9a7a", lw=2, sdist=6)
    canvas.drawPath(poly([(-38, 0), (-70, -10), (-66, 8)]), fill("#1f6a5a"))
    canvas.drawCircle(30, -4, 12, fill("#2f9a7a"))
    canvas.drawCircle(30, -4, 12, stroke(LINE, 2))
    canvas.drawCircle(33, -7, 3, fill("#111111"))
    canvas.drawLine(40, -2, 78, 2, stroke("#222222", 3))
    canvas.drawPath(poly([(18, 2), (26, 10), (36, 4)]), fill("#c83a5a"))
    canvas.save()
    canvas.rotate(-30 + wing * 40)
    w = catmull([(0, -6), (-30, -50), (-10, -60), (12, -10)])
    canvas.drawPath(w, fill("#bfe8e0", 200))
    canvas.drawPath(w, stroke(LINE, 1.6))
    canvas.restore()
    canvas.restore()


# =================================================================== PLANTATION
def plantation(canvas, t=0.0, cam=None, rays=1.0, rain=0.0):
    cam = cam or {}
    layer(canvas, cam, 0.0)
    sky(canvas, "#bfe0c8", "#d8ecd0", "#e8f0d8")
    canvas.restore()
    # far rainforest canopy (hazy)
    layer(canvas, cam, 0.15)
    rnd = random.Random(21)
    for row, (yb, col, hz) in enumerate(((520, "#4f8a5a", 0.55), (600, "#3a7a45", 0.4))):
        for k in range(26):
            x = -300 + k * 100 + rnd.uniform(-30, 30)
            r = rnd.uniform(80, 140)
            canvas.drawCircle(x, yb - rnd.uniform(0, 140), r, fill(mix(col, "#d8ecd0", hz)))
        canvas.drawRect(skia.Rect(-400, yb - 40, W + 400, 1200), fill(mix(col, "#d8ecd0", hz)))
    # tall emergent trees
    for x in (150, 980, 1700):
        canvas.drawRect(skia.Rect(x - 14, 200, x + 14, 700), fill(mix("#6a5a4a", "#d8ecd0", 0.5)))
        for k in range(6):
            canvas.drawCircle(x + rnd.uniform(-160, 160), 200 + rnd.uniform(-70, 60), rnd.uniform(70, 120),
                              fill(mix("#2f6a3a", "#d8ecd0", 0.45)))
    canvas.restore()
    # banana plants giving shade (mid)
    layer(canvas, cam, 0.45)
    canvas.drawRect(skia.Rect(-400, 700, W + 400, 1300), fill("#5a7a3a"))
    for x, hh in ((-40, 560), (520, 620), (1240, 600), (1880, 580)):
        banana_plant(canvas, x, 760, hh, seed=x + 3, col="#5f9a3a")
    for x in (260, 900, 1560):
        cocoa_tree(canvas, x, 760, 430, seed=x, detail=0.6, leaf_color="#2f6a32", lw=2,
                   pods=[("yellow", 0.2, -1), ("green", 0.28, 1)])
    canvas.restore()
    # light rays
    if rays > 0:
        for k, x in enumerate((420, 760, 1180, 1500)):
            ray = poly([(x - 30, -50), (x + 40, -50), (x + 260, H), (x + 120, H)])
            p = fill("#fff6c8", int(42 * rays))
            p.setBlendMode(skia.BlendMode.kScreen)
            p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 18))
            canvas.drawPath(ray, p)
    # ground with leaf litter + empty husks (feed the soil)
    layer(canvas, cam, 0.85)
    ground = catmull([(-300, 860), (400, 835), (1000, 850), (1600, 830), (2200, 850), (2200, 1400), (-300, 1400)])
    canvas.drawPath(ground, grad_paint(lin_grad((0, 830), (0, H), ["#6a7a32", "#4a4a22"])))
    canvas.save(); canvas.clipPath(ground, doAntiAlias=True)
    rnd = random.Random(31)
    for k in range(320):
        x = rnd.uniform(-300, 2200)
        y = rnd.uniform(840, 1100)
        a = rnd.uniform(0, 360)
        col = rnd.choice(["#8a6a32", "#a8803a", "#6a5228", "#7a8a3a", "#b08a4a"])
        canvas.save(); canvas.translate(x, y); canvas.rotate(a)
        canvas.drawOval(skia.Rect(-14, -5, 14, 5), fill(col))
        canvas.restore()
    canvas.drawPaint(noise_paint(0.02, 3, 4, 0.25, blend=skia.BlendMode.kMultiply))
    canvas.restore()
    canvas.restore()
    if rain > 0:
        rnd = random.Random(9)
        for k in range(int(260 * rain)):
            x = (rnd.uniform(-100, 2100) + t * 120) % 2100 - 100
            y = (rnd.uniform(0, 1200) + t * 1300 * rnd.uniform(0.8, 1.2)) % 1200 - 100
            canvas.drawLine(x, y, x - 6, y + 34, stroke("#dfefff", 2, int(150 * rain)))


def plantation_fg_tree(canvas, t=0.0, cam=None, x=420, h=880, pods=None, seed=5):
    cam = cam or {}
    layer(canvas, cam, 1.0)
    cocoa_tree(canvas, x, 960, h, seed=seed, pods=pods or [("yellow", 0.2, -1), ("green", 0.3, 1),
                                                           ("orange", 0.13, 1), ("purple", 0.42, -1),
                                                           ("red", 0.26, -1)],
               leaf_color="#2c5e2a")
    canvas.restore()


# =================================================================== FACTORY (Belgium)
def factory(canvas, t=0.0, cam=None, machines=("roaster", "conveyor", "tank")):
    cam = cam or {}
    layer(canvas, cam, 0.3)
    # back wall: clean white panels, tall windows with daylight
    canvas.drawRect(skia.Rect(-400, -200, W + 400, 820), grad_paint(lin_grad((0, 0), (0, 820), ["#f4f6f8", "#dfe4e9"])))
    for k in range(-2, 12):
        x = k * 220
        canvas.drawLine(x, 0, x, 820, stroke("#cfd6dd", 3))
    for k in range(6):
        x = 40 + k * 340
        win = rrect(x, 80, 220, 380, 10)
        canvas.drawPath(win, grad_paint(lin_grad((x, 80), (x + 220, 460), ["#e8f4fb", "#bcdcef"])))
        canvas.drawPath(win, stroke("#9aa6b0", 5))
        canvas.drawLine(x + 110, 80, x + 110, 460, stroke("#9aa6b0", 4))
        canvas.drawLine(x, 270, x + 220, 270, stroke("#9aa6b0", 4))
        p = fill("#ffffff", 40); p.setBlendMode(skia.BlendMode.kScreen)
        canvas.drawPath(poly([(x, 460), (x + 220, 460), (x + 320, 900), (x + 60, 900)]), p)
    # overhead pipes / beams
    canvas.drawRect(skia.Rect(-400, 20, W + 400, 50), fill("#a8b2bc"))
    for y_, col in ((520, "#b8c2cc"), (548, "#8a5a32")):
        canvas.drawRoundRect(skia.Rect(-400, y_, W + 400, y_ + 16), 8, 8, fill(col))
        canvas.drawRoundRect(skia.Rect(-400, y_, W + 400, y_ + 16), 8, 8, stroke("#6a7480", 2))
    canvas.restore()
    # floor (glossy tiles)
    layer(canvas, cam, 0.9)
    canvas.drawRect(skia.Rect(-400, 820, W + 400, H + 300), grad_paint(lin_grad((0, 820), (0, H), ["#cfd6dc", "#aeb8c0"])))
    for k in range(-10, 30):
        canvas.drawLine(k * 140, 820, k * 140 - 300, H + 100, stroke("#b8c2ca", 2))
    for y_ in (860, 920, 1000):
        canvas.drawLine(-400, y_, W + 400, y_, stroke("#b8c2ca", 2))
    canvas.restore()


def roaster(canvas, x, y, s, t, glow=1.0):
    """large rotating drum roaster (stainless steel, warm inside)."""
    canvas.save()
    canvas.translate(x, y)
    canvas.scale(s, s)
    legs = [rrect(-160, 60, 24, 170, 4), rrect(136, 60, 24, 170, 4)]
    for l in legs:
        cel(canvas, l, "#8e99a4", lw=2.4)
    body = rrect(-200, -110, 400, 190, 40)
    cel(canvas, body, "#c9d1d8", lw=3, sdist=24, shadow="#8e99a4", rimcol="#ffffff")
    # rotating drum front (rivets rotate)
    canvas.drawCircle(0, -15, 82, fill("#aeb8c2"))
    canvas.drawCircle(0, -15, 82, stroke(LINE, 3))
    canvas.drawCircle(0, -15, 52, fill("#3a1d10"))
    canvas.drawCircle(0, -15, 52, grad_paint(rad_grad((0, -15), 52, [C("#ff9a3a", int(190 * glow)), C("#3a1d10", 0)])))
    for k in range(8):
        a = t * 2.2 + k * math.pi / 4
        canvas.drawCircle(math.cos(a) * 68, -15 + math.sin(a) * 68, 6, fill("#7a8590"))
        # tumbling beans inside
        bx, by = math.cos(a * 1.0 + 1) * 30, -15 + math.sin(a + 1) * 26
        canvas.drawOval(skia.Rect(bx - 7, by - 4, bx + 7, by + 4), fill("#6a3a1e"))
    canvas.drawCircle(0, -15, 52, stroke(LINE, 2.6))
    # chimney + hopper
    cel(canvas, rrect(120, -260, 40, 160, 6), "#b8c2cc", lw=2.4)
    cel(canvas, poly([(-150, -200), (-60, -200), (-80, -110), (-130, -110)]), "#c9d1d8", lw=2.4)
    # gauge
    canvas.drawCircle(150, 10, 22, fill("#ffffff"))
    canvas.drawCircle(150, 10, 22, stroke(LINE, 2.4))
    ang = -2.2 + 0.6 * math.sin(t * 0.5)
    canvas.drawLine(150, 10, 150 + math.cos(ang) * 16, 10 + math.sin(ang) * 16, stroke("#c0392b", 3))
    canvas.restore()


def conveyor(canvas, x, y, w, t, speed=60, items="bars", kind="milk"):
    """conveyor belt with moulds / bars moving right."""
    canvas.save()
    canvas.translate(x, y)
    cel(canvas, rrect(0, 0, w, 36, 18), "#5a646e", lw=3)
    for k in range(int(w / 40) + 2):
        xx = (k * 40 + t * speed) % (w + 40) - 20
        if 10 < xx < w - 10:
            canvas.drawLine(xx, 6, xx, 30, stroke("#3f474f", 2))
    for lx in (40, w - 70):
        cel(canvas, rrect(lx, 36, 30, 160, 4), "#8e99a4", lw=2.4)
    if items:
        for k in range(int(w / 180) + 2):
            xx = (k * 180 + t * speed) % (w + 180) - 120
            if -100 < xx < w - 40:
                if items == "bars":
                    chocolate_bar(canvas, xx + 60, -26, 130, 52, kind=kind, wrapper=False)
                elif items == "molds":
                    m = rrect(xx, -30, 140, 32, 6)
                    cel(canvas, m, "#d6dde3", lw=2.4)
                    canvas.drawRect(skia.Rect(xx + 10, -26, xx + 130, -8), fill("#6b3a1e"))
                elif items == "wrapped":
                    chocolate_bar(canvas, xx + 60, -26, 130, 52, kind=kind, wrapper=True)
    canvas.restore()


def melanger(canvas, x, y, s, t, choc="#6b3a1e"):
    """stainless steel tank with a stirring arm and a pour spout of liquid chocolate."""
    canvas.save()
    canvas.translate(x, y)
    canvas.scale(s, s)
    tank = catmull([(-170, -160), (170, -160), (180, 80), (120, 150), (-120, 150), (-180, 80)], tension=0.3)
    cel(canvas, tank, "#c9d1d8", lw=3, sdist=26, shadow="#8e99a4")
    canvas.drawOval(skia.Rect(-170, -190, 170, -130), fill("#aeb8c2"))
    canvas.drawOval(skia.Rect(-150, -180, 150, -140), fill(choc))
    # swirl
    for k in range(3):
        a = t * 2 + k * 2.1
        canvas.drawArc(skia.Rect(-120 + k * 20, -176, 120 - k * 20, -144), math.degrees(a), 120, False,
                       stroke(lighter(choc, 0.3), 3))
    canvas.drawLine(0, -260, 0, -160, stroke("#8e99a4", 14))
    canvas.drawLine(0, -170, math.cos(t * 2) * 110, -160 + math.sin(t * 2) * 10, stroke("#8e99a4", 8))
    # spout + flowing chocolate
    cel(canvas, rrect(160, 40, 90, 30, 10), "#aeb8c2", lw=2.4)
    flow = skia.Path()
    flow.moveTo(236, 70)
    for k in range(12):
        yy = 70 + k * 20
        flow.lineTo(236 + math.sin(t * 6 + k) * 3, yy)
    p = stroke(choc, 16)
    canvas.drawPath(flow, p)
    canvas.drawPath(flow, stroke(lighter(choc, 0.35), 4, 180))
    canvas.restore()
