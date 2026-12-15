"""PART II – on the plantation (scenes 5–10): the cocoa tree, the pod, harvest, fermentation, drying, transport."""
import math, random
import skia
from .gfx import (W, H, C, mix, darker, lighter, catmull, poly, ellipse, rrect, capsule, union, diff, fill, stroke, cel,
                  lin_grad, rad_grad, grad_paint, blurred, LINE, draw_text, ease, ease_out_back, noise_paint, lerp)
from .director import Shot, Track, act
from .characters import Extra
from .envs import layer, sky, plantation, plantation_fg_tree, to_screen
from .world import label_pill, passport_stamp, arrow, progress_bar, journal_page, ROUTE_SHIP, CITIES
from .props import cocoa_flower, cocoa_pod, cocoa_pod_open, cocoa_tree, cocoa_bean, leaf, banana_plant, chocolate_bar, cloud
from .props2 import *
from .props3 import *
from .common import *
from .part1 import A_TRV, SOFIA, PEDRO

ADULT = "#e8a23a"


def bar(c, ctx, stage, t0, appear=None):
    """plantation progress bar (stages 1–4 of the 14-step chain)."""
    a = ramp(ctx.T, t0, 0.5) if appear is None else appear
    if a > 0:
        progress_bar(c, stage, x=360, y=34, w=1200, highlight_pulse=ctx.T, alpha=a)


def worker(seed, outfit=("#e8e0cc", "#4a5a3a")):
    return Extra(seed=seed, adult=True, palette="ecuador", outfit=outfit)


W1 = worker(61, ("#d8e4c8", "#4a4a3a"))
W2 = worker(62, ("#f0d8a8", "#3a4a6a"))


# =====================================================================================================
# PART CARD + SCENE 5 – the cocoa tree
# =====================================================================================================
def sh_part2(c, ctx, t):
    part_card(c, t, "a II-a", "Pe plantația de cacao")


def sh_s5_welcome(c, ctx, t):
    cam = cam_lerp({"x": 0, "zoom": 1.05}, {"x": 40, "zoom": 1.12}, ramp(t, 0, 12))
    plantation(c, t=ctx.T, cam=cam, rays=1.0)
    plantation_fg_tree(c, t=ctx.T, cam=cam, x=1620, h=860, seed=6)
    layer(c, cam, 1.0)
    pt = Track([(ctx.at(38), dict(turn=-0.4, armR=(150, 40), handR="wave", smile=1.0, brows=0.5)),
                (ctx.at(38, "Eu") - 0.1, dict(armR=(40, 120), handR="open", armL=(8, 10), turn=-0.3)),
                (ctx.at(38, "Sofiei") - 0.1, dict(armR=(70, 30), handR="point", look=(-0.8, 0), turn=-0.5))])
    pp = act(ctx, "Pedro", base=dict(turn=-0.4, smile=0.9), track=pt)
    PEDRO.draw(c, 1250, 1070, 0.95, pp)
    ps = act(ctx, "Sofia", base=dict(turn=0.3, smile=0.9, armR=(20, 30)), listen_to="Pedro")
    SOFIA.draw(c, 770, 1090, 1.2, ps)
    pa = act(ctx, "Andrei", base=dict(turn=0.5, smile=0.9, armR=(130, 40), handR="wave"), listen_to="Pedro",
             armR=(130, 40) if ctx.T < ctx.at(38, "Eu") else (14, 20), handR="wave" if ctx.T < ctx.at(38, "Eu") else "open")
    A_TRV.draw(c, 380, 1090, 1.2, pa)
    c.restore()
    scene_title(c, t, "5. Arborele de cacao", t0=0.4)
    label_pill(c, "Bunicul Pedro", 1250, 330, 50, appear=ctx.ap(38, "Pedro"), bg="#ffe7c4")
    label_pill(c, "plantația", 760, 300, 46, appear=ctx.ap(38, "plantație") * (1 - ctx.ap(38, "Pedro", 0.4)))


def sh_s5_tree(c, ctx, t):
    cam = cam_lerp({"x": -60, "zoom": 1.1}, {"x": -20, "zoom": 1.2}, eramp(t, 0, 8))
    plantation(c, t=ctx.T, cam=cam, rays=1.0)
    layer(c, cam, 1.0)
    cocoa_tree(c, 820, 1000, 900, seed=12, pods=[("yellow", 0.2, -1), ("orange", 0.3, 1), ("green", 0.13, 1),
                                                   ("red", 0.42, -1)])
    pp = act(ctx, "Pedro", base=dict(turn=-0.5, armR=(70, 30), handR="point", look=(-0.8, -0.3), smile=0.8))
    PEDRO.draw(c, 1440, 1080, 0.95, pp)
    c.restore()
    label_pill(c, "arborele de cacao", 820, 140, 56, appear=ctx.ap(38, "arborele"), bg="#fff3c4")
    k = ctx.ap(38, "Theobroma")
    if card(c, 1450, 330, 620, 230, appear=k, bg="#fffaf0"):
        draw_text(c, "Theobroma cacao", 0, -20, 58, "#5a3320", weight=800)
        if ctx.ap(38, "hrana") > 0:
            draw_text(c, "= „hrana zeilor”", 0, 62, 50, "#c0532a", weight=800)
        c.restore()


def sh_s5_tall(c, ctx, t):
    """Andrei looks up; the tree is 4–8 m on plantations."""
    cam = {"x": 0, "zoom": 1.0}
    plantation(c, t=ctx.T, cam=cam, rays=0.8)
    layer(c, cam, 1.0)
    G = 1010
    ppm = 105                                  # px per metre (tree and ruler to scale)
    cocoa_tree(c, 1000, G - 60, 6.0 * ppm, seed=12, pods=[("yellow", 0.2, -1), ("orange", 0.3, 1), ("red", 0.42, -1)])
    look = (-0.2, -0.9) if ctx.T < ctx.at(39, "Dar") else (0.3, -1.0)
    at_ = Track([(ctx.at(39), dict(armL=(140, 40), armR=(140, 40), handL="open", handR="open", brows=1.0, smile=1.0)),
                 (ctx.at(39, "Dar") - 0.1, dict(armL=(10, 20), armR=(60, 100), handR="point", brows=0.4, smile=0.4)),
                 (ctx.at(40), dict(armR=(10, 20), handR="open", smile=0.7))])
    pa = act(ctx, "Andrei", base=dict(turn=0.5, look=look), track=at_, listen_to="Pedro")
    A_TRV.draw(c, 430, G + 140, 1.3, pa)
    pp = act(ctx, "Pedro", base=dict(turn=-0.4, smile=0.8), listen_to="Andrei",
             armR=(110, 60) if ctx.T > ctx.at(40, "patru") else (10, 10), handR="open")
    PEDRO.draw(c, 1660, G + 120, 1.0, pp)
    c.restore()
    k = max(ctx.ap(39, "înalt", 1.2), ctx.ap(40, "patru", 0.8))
    GR = G - 60
    ruler_v(c, 1290, GR, ppm, 8, label_fmt="{} m", marks=(0, 2, 4, 6, 8), appear=k)
    a = max(ctx.ap(40, "patru", 0.5), 0)
    if a > 0:
        hb = GR - 4 * ppm - (4 * ppm) * ctx.ap(40, "opt", 0.5)
        c.drawRect(skia.Rect(1306, hb, 1340, GR - 4 * ppm + 2), fill("#3f8a3a", int(170 * a)))
        label_pill(c, "4–8 metri", 1480, GR - 6 * ppm, 54, appear=ctx.ap(40, "opt"), bg="#e8f6e0", border="#3f8a3a")
    label_pill(c, "„hrana zeilor”", 520, 260, 50, appear=ctx.ap(39, "Hrana") * (1 - ctx.ap(39, "Dar", 0.4)))
    if ctx.ap(39, "înalt") > 0 and ctx.T < ctx.at(40, "patru"):
        label_pill(c, "Cât de înalt?", 520, 260, 50, appear=ctx.ap(39, "înalt"), bg="#ffe7c4")


def sh_s5_shade(c, ctx, t):
    """big glossy leaves, shade of taller trees such as banana plants."""
    if ctx.T < ctx.at(40, "le place") - 0.15:
        # leaf close-up
        c.drawRect(skia.Rect(0, 0, W, H), grad_paint(lin_grad((0, 0), (0, H), ["#cfe6c8", "#9ac08a"])))
        for k, (x, y, L, a) in enumerate(((560, 640, 620, -20), (1080, 560, 700, 15), (1500, 720, 560, -8))):
            kk = ease_out_back(min(1, ctx.ap(40, "frunze", 0.6, delay=k * 0.15)))
            if kk > 0:
                leaf(c, x - L * 0.45 * kk, y, L * kk, a, color=("#2c5e2a", "#3a6e30", "#8a3a2a")[k] if k < 2 else "#2f6a32",
                     width=0.38, lw=3)
        # glossy highlights
        g = ctx.ap(40, "lucioase", 0.8)
        if g > 0:
            for x, y in ((520, 600), (1060, 520), (1480, 690)):
                soft_glint(c, x, y, g, ctx.T)
        label_pill(c, "frunze mari", 640, 220, 54, appear=ctx.ap(40, "mari"), bg="#e8f6e0", border="#3f8a3a")
        label_pill(c, "și lucioase", 1250, 220, 54, appear=ctx.ap(40, "lucioase"), bg="#e8f6e0", border="#3f8a3a")
        return
    # shade diagram
    cam = {"x": 0, "zoom": 1.0}
    sky(c, "#9fd0f0", "#cfe8f4", "#e8f2e0")
    icon_sun(c, 1700, 150, 80, ctx.T)
    c.drawRect(skia.Rect(0, 900, W, H), fill("#6a7a32"))
    for x, h in ((450, 820), (1420, 860)):
        banana_plant(c, x, 920, h, seed=x, col="#5f9a3a", bunch=True)
    # shade cone
    sh = ctx.ap(40, "umbra", 0.8)
    if sh > 0:
        c.drawPath(poly([(1400, 260), (1640, 240), (1300, 920), (720, 920)]), fill("#1a3a1a", int(60 * sh)))
        arrow(c, 1680, 250, 1500, 300, color="#ffc93a", w=8, progress=sh)
    cocoa_tree(c, 950, 930, 520, seed=12, pods=[("yellow", 0.2, -1), ("orange", 0.3, 1)])
    label_pill(c, "umbră", 1000, 260, 52, appear=sh, bg="#e3f0ff", border="#4a7ab0")
    label_pill(c, "bananier", 450, 140, 52, appear=ctx.ap(40, "bananierii"), pointer=(450, 260), bg="#e8f6e0",
               border="#3f8a3a")
    label_pill(c, "copaci mai înalți", 1420, 120, 48, appear=ctx.ap(40, "înalți"), bg="#e8f6e0", border="#3f8a3a")
    label_pill(c, "arbore de cacao", 950, 700, 44, appear=ctx.ap(40, "umbra", delay=0.3))


def soft_glint(c, x, y, k, t):
    p = fill("#ffffff", int(170 * k))
    p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 8))
    c.drawOval(skia.Rect(x - 70, y - 14, x + 70, y + 14), p)
    r = 18 * k * (0.8 + 0.2 * math.sin(t * 4))
    c.drawPath(poly([(x, y - r * 2), (x + r * 0.4, y), (x, y + r * 2), (x - r * 0.4, y)]), fill("#ffffff", 220))
    c.drawPath(poly([(x - r * 2, y), (x, y - r * 0.4), (x + r * 2, y), (x, y + r * 0.4)]), fill("#ffffff", 220))


def sh_s5_young(c, ctx, t):
    """a young tree gives its first fruit only after a few years."""
    paper_bg(c, "#eef4e0", "#d8e6c0")
    c.drawRect(skia.Rect(0, 860, W, H), fill("#8a6a3a"))
    g = eramp(ctx.T, ctx.at(40, "Un arbore"), ctx.at(40, "fructe") - ctx.at(40, "Un arbore") + 0.2)
    sapling(c, 960, 870, g)
    years = int(g * 4.99)
    for i in range(5):
        x = 360 + i * 300
        on = g * 4.99 >= i
        c.drawCircle(x, 980, 30, fill("#e8b84a" if on else "#c8b890"))
        icon_sun(c, x, 980, 18, ctx.T * 0.3) if on else None
    label_pill(c, "un arbore tânăr", 960, 160, 54, appear=ctx.ap(40, "tânăr"))
    label_pill(c, "după câțiva ani", 960, 260, 54, appear=ctx.ap(40, "câțiva"), bg="#fff3c4")
    label_pill(c, "primele fructe!", 1320, 520, 50, appear=ctx.ap(40, "fructe", delay=0.2),
               pointer=(1000, 690), bg="#ffe7c4")


def sh_s5_flowers(c, ctx, t):
    """small white/pink flowers growing straight on the trunk; Andrei asks where the fruit grows."""
    c.drawRect(skia.Rect(0, 0, W, H), grad_paint(lin_grad((0, 0), (0, H), ["#bcd8b4", "#8aaa7a"])))
    # trunk close-up
    tr = catmull([(760, -40), (1160, -40), (1180, 400), (1210, H + 40), (720, H + 40), (750, 400)], tension=0.3)
    cel(c, tr, "#6e5a44", lw=4, sdist=60)
    c.save(); c.clipPath(tr, doAntiAlias=True)
    c.drawPaint(noise_paint(0.03, 3, 12, 0.35, blend=skia.BlendMode.kMultiply))
    rnd = random.Random(3)
    for k in range(18):
        y = rnd.uniform(0, H)
        c.drawLine(760, y, 1180, y + rnd.uniform(-20, 20), stroke("#4a3a2a", 3, 90))
    c.restore()
    k = ctx.ap(40, "florile", 1.0)
    rnd = random.Random(7)
    spots = [(rnd.uniform(800, 1120), rnd.uniform(200, 900)) for _ in range(9)]
    for i, (x, y) in enumerate(spots):
        kk = clamp01(k * 9 - i)
        if kk > 0:
            for j in range(3):
                cocoa_flower(c, x + (j - 1) * 26, y + (j % 2) * 18, 22 * ease_out_back(kk))
    label_pill(c, "flori mici", 450, 300, 56, appear=ctx.ap(40, "mici"), pointer=spots[0], bg="#fdeef2",
               border="#c98a9a")
    label_pill(c, "albe sau rozalii", 440, 530, 52, appear=ctx.ap(40, "albe"), pointer=spots[3], bg="#fdeef2",
               border="#c98a9a")
    label_pill(c, "direct pe trunchi!", 450, 760, 56, appear=ctx.ap(40, "trunchi"), pointer=(780, 700), bg="#fff3c4")
    # Andrei peeks in and asks
    if ctx.T > ctx.at(41) - 0.4:
        kk = eramp(ctx.T, ctx.at(41) - 0.4, 0.6)
        tr_ = Track([(ctx.at(41), dict(armR=(40, 120), handR="point", brows=1.0)),
                     (ctx.at(41, "Și"), dict(armR=(60, 70), handR="open", look=(-0.5, -0.6), expr="think"))])
        pa = act(ctx, "Andrei", base=dict(turn=-0.5, smile=0.5), track=tr_)
        A_TRV.draw(c, 1640 + (1 - kk) * 500, 1260, 1.45, pa)
        thought_bubble(c, 1540, 200, 260, 200, appear=ctx.ap(41, "fructele"), tail=(1620, 420))
        if ctx.ap(41, "fructele") > 0:
            cocoa_pod(c, 1500, 200, 110, angle=-70, color="yellow", lw=2.6)
            draw_text(c, "?", 1600, 240, 100, "#c8473a", weight=800)


def sh_s5_pods(c, ctx, t):
    """pods on the trunk and the thick branches."""
    cam = {"x": 0, "zoom": 1.0}
    plantation(c, t=ctx.T, cam=cam, rays=0.6)
    layer(c, cam, 1.0)
    G = 1060
    cocoa_tree(c, 960, G, 1100, seed=21, pods=[], flowers=True)
    k1 = ctx.ap(42, "trunchi", 0.5)
    k2 = ctx.ap(42, "ramurile", 0.5)
    trunk_pods = [(910, 860, "yellow", 12), (1010, 760, "orange", -14), (900, 700, "green", 10), (1012, 920, "red", -8)]
    for i, (x, y, col, a) in enumerate(trunk_pods):
        kk = ease_out_back(clamp01(k1 * 4 - i))
        if kk > 0:
            cocoa_pod(c, x, y, 150 * kk, angle=a, color=col, lw=2.6)
    branch_pods = [(830, 560, "purple", 20), (1130, 560, "yellow", -24)]
    for i, (x, y, col, a) in enumerate(branch_pods):
        kk = ease_out_back(clamp01(k2 * 2 - i))
        if kk > 0:
            cocoa_pod(c, x, y, 130 * kk, angle=a, color=col, lw=2.6)
    c.restore()
    label_pill(c, "pe trunchi", 480, 800, 56, appear=k1, pointer=(900, 820), bg="#fff3c4")
    label_pill(c, "pe ramurile groase", 1480, 400, 54, appear=k2, pointer=(1130, 540), bg="#fff3c4")
    if k2 > 0:
        check_mark(c, 260, 800, 60, k1)
        check_mark(c, 1830, 400, 60, k2)


def sh_s5_needs(c, ctx, t):
    """needs: warmth, rain, rich soil, clean water → we take care of nature."""
    if ctx.T < ctx.at(42, "De aceea") - 0.2:
        cam = {"x": 30 - t * 6, "zoom": 1.1}
        plantation(c, t=ctx.T, cam=cam, rays=1.0, rain=ctx.ap(42, "ploaie", 1.0) * 0.7 * (1 - ctx.ap(42, "sol", 0.6)))
        plantation_fg_tree(c, t=ctx.T, cam=cam, x=960, h=900)
        items = (("căldură", "căldură", "sun"), ("ploaie", "ploaie", "rain"), ("sol", "sol bogat", "soil"),
                 ("apă", "apă curată", "drop"))
        for i, (key, lab, ic) in enumerate(items):
            k = ctx.ap(42, key, 0.45)
            x = 260 + i * 466
            if card(c, x, 230, 300, 280, appear=k):
                if ic == "sun":
                    icon_sun(c, 0, -30, 70, ctx.T)
                elif ic == "rain":
                    icon_rain(c, 0, -40, 80, ctx.T)
                elif ic == "soil":
                    c.drawPath(rrect(-110, -40, 220, 70, 16), fill("#6a4a2a"))
                    for j in range(7):
                        c.drawCircle(-90 + j * 30, -40 + (j % 3) * 18, 10, fill("#4a3018"))
                    c.drawLine(0, -40, 0, -110, stroke("#3f8a3a", 8))
                    leaf(c, 0, -100, 60, -40, color="#5f9a3a", width=0.45, lw=2)
                    leaf(c, 0, -90, 60, -140, color="#5f9a3a", width=0.45, lw=2)
                else:
                    icon_drop(c, 0, -40, 70)
                draw_text(c, lab, 0, 100, 44, "#5a3320", weight=800)
                c.restore()
        return
    # nature: forest + river + cocoa
    sky(c, "#a8d8f0", "#d8ecd8", "#e8f2e0")
    c.drawRect(skia.Rect(0, 560, W, H), fill("#4f8a3a"))
    rnd = random.Random(5)
    for k in range(22):
        x = -60 + k * 95 + rnd.uniform(-20, 20)
        c.drawCircle(x, 560 - rnd.uniform(40, 140), rnd.uniform(90, 140), fill(mix("#2f6a3a", "#a8d8f0", 0.25)))
    river(c, 820, ctx.T, wdt=90)
    for x in (380, 1500):
        cocoa_tree(c, x, 1020, 460, seed=x, pods=[("yellow", 0.25, 1), ("orange", 0.3, -1)])
    k = ctx.ap(42, "grijă", 0.6)
    if k > 0:
        heart(c, 960, 380, 120 * ease_out_back(min(1, k)))
    label_pill(c, "Avem grijă de natură", 960, 160, 60, appear=ctx.ap(42, "grijă"), bg="#e8f6e0", border="#3f8a3a")
    label_pill(c, "pădure", 260, 300, 50, appear=ctx.ap(42, "pădure"), bg="#e8f6e0", border="#3f8a3a")
    label_pill(c, "apă", 1100, 720, 50, appear=ctx.ap(42, "apă", occ=1), bg="#e3f0ff", border="#4a7ab0")
    label_pill(c, "= cacao", 1560, 300, 54, appear=ctx.ap(42, "cacao"), bg="#fff3c4")


# =====================================================================================================
# SCENE 6 – the pod
# =====================================================================================================
def kids_pod_pose(ctx):
    return Track([(ctx.at(43), dict(armR=(48, 110), handR="hold", turn=0.35)),
                  (ctx.at(44), dict(armR=(48, 110), handR="hold", turn=0.35, look=(-0.6, 0)))])


def sh_s6_pod(c, ctx, t):
    cam = cam_lerp({"x": 0, "zoom": 1.25}, {"x": 20, "zoom": 1.32}, ramp(t, 0, 9))
    plantation(c, t=ctx.T, cam=cam, rays=1.0)
    layer(c, cam, 1.0)
    G = 1080
    ps = act(ctx, "Sofia", base=dict(turn=0.35, smile=0.9, armR=(48, 110), handR="hold"), listen_to="Andrei")
    SOFIA.draw(c, 1080, G, 1.25, ps)
    hx, hy = SOFIA.hand_pos(1080, G, 1.25, ps, "R")
    cocoa_pod(c, hx - 20, hy - 40, 190, angle=-75, color="yellow", lw=3, stalk=False)
    tr_ = Track([(ctx.at(44), dict(armR=(60, 110), handR="point", brows=0.9, smile=1.0))])
    pa = act(ctx, "Andrei", base=dict(turn=0.5, smile=0.8, look=(0.6, 0.1)), track=tr_, listen_to="Sofia")
    A_TRV.draw(c, 600, G, 1.25, pa)
    c.restore()
    scene_title(c, t, "6. Fructul de cacao", t0=0.3)
    px, py = to_screen(cam, 1.0, hx - 20, hy - 40)
    label_pill(c, "fructul de cacao", 1500, 300, 54, appear=ctx.ap(43, "fruct"), pointer=(px + 40, py - 60),
               bg="#fff3c4")
    label_pill(c, "= păstaie", 1500, 400, 52, appear=ctx.ap(43, "păstaie"))
    k = ctx.ap(44, "pepene", 0.5)
    if card(c, 360, 260, 420, 250, appear=k):
        melon(c, -80, -20, 0.95)
        draw_text(c, "≈", 40, 0, 80, "#c0532a", weight=800)
        cocoa_pod(c, 130, -20, 120, angle=-80, color="yellow", lw=2.4, stalk=False)
        draw_text(c, "mic și lunguieț", 0, 95, 40, "#5a3320", weight=800)
        c.restore()


def sh_s6_size(c, ctx, t):
    paper_bg(c)
    ppc = 24                                    # px per cm
    x0 = 600
    L = 30 * ppc * (0.5 + 0.5 * eramp(ctx.T, ctx.at(45, "treizeci") - 0.2, 0.8)) if ctx.T > ctx.at(45, "cincisprezece") - 0.3 else 0
    kpod = ctx.ap(45, "Are", 0.5)
    if kpod > 0:
        lnk = 15 * ppc if ctx.T < ctx.at(45, "treizeci") - 0.2 else L
        LL = max(20, lnk) * ease_out_back(min(1, kpod))
        cocoa_pod(c, x0 - 0.08 * LL, 330, LL, angle=-90, color="orange", lw=3, stalk=False)
    ruler_h(c, x0, 460, ppc, 30, appear=ctx.ap(45, "cincisprezece", 0.8), marks=(0, 15, 30))
    label_pill(c, "15–30 cm", 1600, 520, 60, appear=ctx.ap(45, "centimetri"), bg="#fff3c4")
    cols = (("verde", "green", "verde"), ("galben", "yellow", "galben"), ("portocaliu", "orange", "portocaliu"),
            ("roșu", "red", "roșu"), ("mov", "purple", "mov"))
    for i, (key, col, lab) in enumerate(cols):
        k = ctx.ap(45, key, 0.45)
        x = 330 + i * 315
        if k > 0:
            cocoa_pod(c, x, 760, 200 * ease_out_back(min(1, k)), angle=-80, color=col, lw=2.8)
            label_pill(c, lab, x, 930, 46, appear=k)


def sh_s6_open(c, ctx, t):
    """the pod is opened: beans in white pulp; Sofia tastes the sweet-sour pulp."""
    c.drawRect(skia.Rect(0, 0, W, H), grad_paint(lin_grad((0, 0), (0, H), ["#cfe6c8", "#a8c89a"])))
    c.drawPaint(noise_paint(0.004, 3, 5, 0.18, blend=skia.BlendMode.kMultiply))
    # wooden table
    tab = rrect(-40, 640, W + 80, 500, 30)
    cel(c, tab, "#a8743a", lw=4, sdist=30)
    for k in range(4):
        c.drawLine(0, 700 + k * 100, W, 690 + k * 100, stroke("#8a5a2a", 3, 120))
    op = eramp(ctx.T, ctx.at(45, "deschidem") + 0.2, 0.8)
    cx, cy = 820, 640
    if op < 0.5:
        sp = op * 2
        cocoa_pod(c, cx, cy - 260, 480, angle=0, color="yellow", lw=3.4, stalk=False)
        if sp > 0:
            c.drawLine(cx, cy - 220, cx, cy - 220 + 480 * sp, stroke("#6a4a2a", 6))
    else:
        cocoa_pod_open(c, cx, cy, 480, color="yellow", n_beans=12, lw=3.4)
    label_pill(c, "multe boabe", 1420, 300, 56, appear=ctx.ap(46, "boabe"), pointer=(cx + 150, cy - 60), bg="#fff3c4")
    label_pill(c, "pulpă albă", 1420, 420, 56, appear=ctx.ap(46, "pulpă"), pointer=(cx + 230, cy + 80))
    # Sofia tastes
    if ctx.T > ctx.at(47) - 0.5:
        kk = eramp(ctx.T, ctx.at(47) - 0.5, 0.6)
        tr_ = Track([(ctx.at(47), dict(armR=(120, 150), handR="hold", smile=1.0)),
                     (ctx.at(47, "Eu"), dict(armR=(30, 40), handR="open", smile=1.0, blush=0.4))])
        ps = act(ctx, "Sofia", base=dict(turn=-0.5), track=tr_)
        SOFIA.draw(c, 1580 + (1 - kk) * 500, 1240, 1.3, ps)
        label_pill(c, "dulce-acrișoară", 1500, 560, 54, appear=ctx.ap(47, "dulce"), bg="#ffe7c4")
    if ctx.T < ctx.at(47) and ctx.T > ctx.at(45, "Hai") - 0.2:
        # an adult's hands do the cutting
        hk = ctx.ap(45, "deschidem", 0.4) * (1 - ramp(ctx.T, ctx.at(45, "deschidem") + 1.2, 0.4))
        if hk > 0:
            machete(c, cx + 60, cy - 240 + 520 * op, 1.4, angle=200)
            label_pill(c, "un adult deschide fructul", 960, 140, 44, appear=hk, bg="#fff3dc")


def sh_s6_count(c, ctx, t):
    """20–60 beans in one pod; beans are the treasure: chocolate is made from them."""
    paper_bg(c, "#f4ead6", "#e2cca6")
    pk = eramp(ctx.T, ctx.at(48) - 0.5, 0.5)
    if pk > 0:
        c.save()
        c.translate(200, 520)
        c.scale(0.6 + 0.4 * ease_out_back(pk), 0.6 + 0.4 * ease_out_back(pk))
        cocoa_pod(c, 0, -170, 300, angle=0, color="yellow", lw=3)
        c.restore()
        label_pill(c, "1 fruct", 200, 860, 50, appear=pk, bg="#fff3c4")
    k = eramp(ctx.T, ctx.at(48, "douăzeci") - 0.2, 2.0)
    n = int(20 + 40 * eramp(ctx.T, ctx.at(48, "șaizeci") - 0.3, 0.9)) if ctx.T > ctx.at(48, "șaizeci") - 0.3 else int(20 * k)
    for i in range(60):
        row, col = divmod(i, 12)
        x, y = 420 + col * 70, 330 + row * 80
        if i < n:
            c.drawCircle(x, y, 30, fill("#f6f1e6"))
            cocoa_bean(c, x, y, 24, stage="fresh", angle=(i * 37) % 60 - 30)
    if n > 0:
        draw_text(c, str(n), 1560, 420, 160, "#c0532a", weight=800)
        draw_text(c, "de boabe", 1560, 500, 54, "#5a3320", weight=800)
    label_pill(c, "într-un fruct: 20–60 de boabe", 960, 150, 56, appear=ctx.ap(48, "șaizeci", delay=0.4), bg="#fff3c4")
    tk = ctx.ap(48, "comoara", 0.8)
    if tk > 0:
        for j in range(10):
            a = j * 36 + ctx.T * 40
            r = 380 + 30 * math.sin(ctx.T * 3 + j)
            x, y = 805 + math.cos(math.radians(a)) * r, 480 + math.sin(math.radians(a)) * r * 0.45
            s = 14 * tk * (0.6 + 0.4 * math.sin(ctx.T * 5 + j))
            c.drawPath(poly([(x, y - s * 2), (x + s * 0.5, y), (x, y + s * 2), (x - s * 0.5, y)]), fill("#ffd27a"))
        label_pill(c, "comoara noastră", 560, 840, 54, appear=tk, bg="#ffe7c4")
    ck = ctx.ap(48, "ciocolata", 0.6)
    if ck > 0:
        arrow(c, 1150, 860, 1400, 860, color="#8a4b22", w=12, progress=ck)
        chocolate_bar(c, 1640, 860, 320 * ease_out_back(min(1, ck)), 150 * ease_out_back(min(1, ck)), kind="dark",
                      wrapper=False)


# =====================================================================================================
# SCENE 7 – harvest
# =====================================================================================================
def sh_s7_ripe(c, ctx, t):
    cam = cam_lerp({"x": 0, "zoom": 1.05}, {"x": 0, "zoom": 1.15}, ramp(t, 0, 12))
    plantation(c, t=ctx.T, cam=cam, rays=1.0)
    layer(c, cam, 1.0)
    G = 1060
    cocoa_tree(c, 960, G, 1050, seed=21, pods=[], flowers=True)
    pods = [(905, 880, "green", 12, False), (1012, 790, "yellow", -14, True), (898, 700, "green", 10, False),
            (1014, 930, "orange", -8, True), (840, 570, "red", 20, True), (1120, 560, "green", -24, False)]
    for x, y, col, a, ripe in pods:
        cocoa_pod(c, x, y, 150, angle=a, color=col, lw=2.6)
    c.restore()
    k = ctx.ap(49, "coapte", 0.5)
    for i, (x, y, col, a, ripe) in enumerate(pods):
        sx, sy = to_screen(cam, 1.0, x, y)
        if ripe:
            check_mark(c, sx + 70, sy - 50, 44, clamp01(k * 3 - i * 0.4))
        else:
            kk = clamp01(k * 3 - i * 0.4)
            if kk > 0:
                c.drawCircle(sx + 70, sy - 50, 30 * kk, fill("#fffaf0"))
                c.drawCircle(sx + 70, sy - 50, 30 * kk, stroke("#8a6a4a", 4))
                c.drawLine(sx + 70, sy - 50, sx + 70, sy - 68 * kk, stroke("#8a6a4a", 4))
                c.drawLine(sx + 70, sy - 50, sx + 84 * kk, sy - 50, stroke("#8a6a4a", 4))
    label_pill(c, "nu se coc toate deodată", 960, 180, 50, appear=ctx.ap(49, "deodată") * (1 - ctx.ap(49, "culoare", 0.4)))
    ck = ctx.ap(49, "culoare", 0.6)
    if card(c, 960, 190, 900, 200, appear=ck):
        for i, col in enumerate(("green", "yellow", "orange")):
            cocoa_pod(c, -300 + i * 300, -10, 120, angle=-80, color=col, lw=2.4, stalk=False)
        arrow(c, -230, -10, -80, -10, color="#8a4b22", w=8)
        arrow(c, 70, -10, 220, -10, color="#8a4b22", w=8)
        draw_text(c, "necopt", -300, 80, 36, "#5a3320", weight=800)
        draw_text(c, "copt", 150, 80, 36, "#3a7a3a", weight=800)
        c.restore()
    bar(c, ctx, 0, ctx.T - t + 3.6)
    scene_title(c, t, "7. Recoltarea", t0=0.3, dur=2.6)


def sh_s7_cut(c, ctx, t):
    """only adults harvest, with sharp tools; careful, without hurting the tree."""
    cam = {"x": 0, "zoom": 1.15}
    plantation(c, t=ctx.T, cam=cam, rays=1.0)
    layer(c, cam, 1.0)
    G = 1060
    cocoa_tree(c, 780, G, 1000, seed=21, pods=[("green", 0.13, -1), ("red", 0.42, -1)], flowers=True)
    cut = ctx.at(49, "Tăiem")
    fall = eramp(ctx.T, cut + 0.9, 0.5)
    pod_x, pod_y = 830, 760 + fall * 230
    cocoa_pod(c, pod_x, pod_y, 150, angle=-14 + fall * 70, color="yellow", lw=2.6)
    # basket
    cel(c, catmull([(860, G - 10), (850, G - 120), (1060, G - 120), (1050, G - 10)], tension=0.2), "#c8a26a", lw=3)
    for k in range(3):
        cocoa_pod(c, 900 + k * 60, G - 120, 90, angle=80, color=("orange", "yellow", "red")[k], lw=2, stalk=False)
    swing = math.sin(clamp01((ctx.T - cut - 0.3) / 0.6) * math.pi)
    pp = act(ctx, "Pedro", base=dict(turn=-0.5, armR=(55 + 20 * swing, 80 - 40 * swing, 0.9), handR="fist",
                                      look=(-0.7, -0.4), smile=0.5))
    PEDRO.draw(c, 1160, G, 0.95, pp)
    hx, hy = PEDRO.hand_pos(1160, G, 0.95, pp, "R")
    machete(c, hx, hy, 0.9, angle=180 + 30 * swing)
    c.restore()
    bar(c, ctx, 0, -10)
    label_pill(c, "doar adulții", 1500, 260, 58, appear=ctx.ap(49, "adulții"), bg="#ffe7c4")
    k = ctx.ap(49, "tăioase", 0.5)
    if k > 0:
        warning(c, 1500, 420, 0.9 * ease_out_back(min(1, k)))
        label_pill(c, "unelte tăioase", 1500, 540, 46, appear=k)
    gk = ctx.ap(49, "grijă", 0.5)
    label_pill(c, "cu grijă, fără să rănim arborele", 640, 200, 48, appear=gk, bg="#e8f6e0", border="#3f8a3a")
    if gk > 0:
        tx, ty = to_screen(cam, 1.0, 780, 800)
        heart(c, tx - 90, ty, 40 * ease_out_back(min(1, gk)))


def sh_s7_open(c, ctx, t):
    """beans and pulp are scooped out; empty husks stay on the ground to feed the soil."""
    cam = {"x": 0, "zoom": 1.1}
    plantation(c, t=ctx.T, cam=cam, rays=1.0)
    layer(c, cam, 1.0)
    G = 980
    # Andrei asks first
    pa = act(ctx, "Andrei", base=dict(turn=0.5, smile=0.7, armR=(40, 110), handR="open"), listen_to="Pedro",
             brows=0.8 if ctx.T < ctx.at(51) else 0.3)
    A_TRV.draw(c, 300, G + 100, 1.2, pa)
    # workers opening pods at a heap
    for x, y in ((760, G - 10), (820, G + 10), (700, G + 20), (880, G - 4)):
        cocoa_pod(c, x, y - 30, 120, angle=85, color="orange", lw=2.2, stalk=False)
    p1 = act(ctx, "w1", base=dict(turn=0.4, armL=(40, 110), handL="hold", armR=(40, 110), handR="hold"))
    W1.draw(c, 1000, G, 0.92, p1)
    hl, hr = W1.hand_pos(1000, G, 0.92, p1, "L"), W1.hand_pos(1000, G, 0.92, p1, "R")
    cocoa_pod_open(c, (hl[0] + hr[0]) / 2 + 30, (hl[1] + hr[1]) / 2 - 10, 150, color="orange", n_beans=7, lw=2.2)
    if ctx.T > ctx.at(51, "scoatem"):
        for j in range(4):
            ph = ((ctx.T * 1.3) + j * 0.25) % 1
            bx = lerp((hl[0] + hr[0]) / 2 + 60, 1250, ph)
            by = lerp((hl[1] + hr[1]) / 2, G - 150, ph) - math.sin(ph * math.pi) * 80
            cocoa_bean(c, bx, by, 14, stage="pulp")
    pp = act(ctx, "Pedro", base=dict(turn=-0.4, armR=(50, 100), handR="hold", smile=0.7), listen_to="Andrei")
    PEDRO.draw(c, 1520, G, 0.95, pp)
    # bucket with beans
    bk = catmull([(1180, G), (1160, G - 140), (1340, G - 140), (1320, G)], tension=0.1)
    cel(c, bk, "#e8e0cc", lw=3)
    fillk = eramp(ctx.T, ctx.at(51, "scoatem"), 4.0)
    if fillk > 0:
        c.drawOval(skia.Rect(1172, G - 150 - 10 * fillk, 1328, G - 120 - 10 * fillk), fill("#f1ece0"))
        for k in range(int(10 * fillk)):
            cocoa_bean(c, 1190 + (k % 5) * 30, G - 140 - (k // 5) * 10, 12, stage="pulp")
    # husks
    hk = ctx.ap(51, "Cojile", 0.8)
    for i in range(5):
        x = 560 + i * 90
        if hk > 0:
            c.save(); c.translate(x, G + 30 + (i % 2) * 20); c.rotate(i * 30); c.scale(hk, hk)
            cel(c, catmull([(-60, 0), (0, -26), (60, 0), (0, 14)], tension=0.4), "#c88a3a", lw=2.2)
            c.drawOval(skia.Rect(-44, -10, 44, 6), fill("#e8d8a8"))
            c.restore()
    c.restore()
    bar(c, ctx, 0, -10)
    label_pill(c, "Și apoi?", 300, 360, 50, appear=ctx.ap(50) * (1 - ctx.ap(51, "Apoi", 0.4)), bg="#ffe7c4")
    label_pill(c, "boabe cu pulpă", 1260, 640, 48, appear=ctx.ap(51, "boabele"), pointer=(1250, 900), bg="#fff3c4")
    sk = ctx.ap(51, "solul", 0.6)
    label_pill(c, "cojile hrănesc solul", 700, 640, 50, appear=ctx.ap(51, "Cojile"), pointer=(700, 1000),
               bg="#e8f6e0", border="#3f8a3a")
    arrow(c, 700, 940, 700, 1050, color="#3f8a3a", w=10, progress=sk)


def sh_s7_kids(c, ctx, t):
    """children don't do heavy or dangerous work: they go to school and play."""
    paper_bg(c, "#f6ead2", "#ead6b2")
    ps = act(ctx, "Sofia", base=dict(turn=0.3, smile=0.8,
                                       armR=(60, 100) if ctx.T > ctx.at(52, "Copiii") else (20, 20), handR="open"))
    SOFIA.draw(c, 300, 1200, 1.35, ps)
    items = ((ctx.ap(52, "grele", 0.5), "fără munci grele", "sack"), (ctx.ap(52, "periculoase", 0.5), "fără munci periculoase", "knife"),
             (ctx.ap(52, "școală", 0.5), "la școală", "school"), (ctx.ap(52, "joace", 0.5), "la joacă", "ball"))
    for i, (k, lab, ic) in enumerate(items):
        x = 780 + (i % 2) * 560
        y = 300 + (i // 2) * 420
        if card(c, x, y, 460, 330, appear=k):
            if ic == "sack":
                jute_sack(c, 0, 60, 0.7)
                cross_out(c, 0, -10, 110, min(1, k * 1.5))
            elif ic == "knife":
                machete(c, -90, -20, 0.9, angle=-10)
                cross_out(c, 0, -20, 110, min(1, k * 1.5))
            elif ic == "school":
                c.drawPath(rrect(-110, -60, 220, 120, 8), fill("#f4efe6")); c.drawPath(rrect(-110, -60, 220, 120, 8), stroke(LINE, 3))
                c.drawPath(poly([(-130, -60), (0, -130), (130, -60)]), fill("#b0472e"))
                c.drawPath(rrect(-20, 0, 40, 60, 4), fill("#7a4a26"))
                check_mark(c, 140, -100, 40, k)
            else:
                football(c, 0, -20, 70, rot=ctx.T * 100)
                check_mark(c, 140, -100, 40, k)
            draw_text(c, lab, 0, 140, 40, "#5a3320", weight=800)
            c.restore()
    label_pill(c, "Știai?", 960, 420, 84, appear=ctx.ap(52) * (1 - ctx.ap(52, "copiii", 0.4)), bg="#ffe7c4")
    label_pill(c, "Copiii:", 1060, 70, 50, appear=ctx.ap(52, "copiii"), bg="#fff3c4")
    bar(c, ctx, 0, -10, appear=0.0)


def sh_s7_fair(c, ctx, t):
    """farmers' work must be paid fairly; many people's work goes into every bean."""
    plantation(c, t=ctx.T, cam={"x": 0, "zoom": 1.1}, rays=0.6)
    c.drawRect(skia.Rect(0, 0, W, H), fill("#f6ead2", 150))
    k = ctx.ap(53, "plătită", 0.6)
    if card(c, 560, 360, 640, 420, appear=k):
        coins(c, -160, 60, 1.3)
        handshake(c, 90, 0, 1.2)
        draw_text(c, "plătită corect", 0, 170, 50, "#5a3320", weight=800)
        c.restore()
    pp = act(ctx, "Pedro", base=dict(turn=-0.3, smile=0.8, armR=(60, 100), handR="open"))
    PEDRO.draw(c, 1500, 1200, 0.95, pp)
    mk = ctx.ap(53, "muncii", 0.6)
    if mk > 0:
        chain = (("fermieri", "#3fa86a"), ("șoferi", "#2f7a8a"), ("marinari", "#2f4c7e"), ("muncitori", "#e8a23a"))
        for i, (lab, col) in enumerate(chain):
            kk = clamp01(mk * 4 - i)
            x = 200 + i * 300
            if kk > 0:
                c.save(); c.translate(x, 880); c.scale(ease_out_back(kk), ease_out_back(kk))
                c.drawCircle(0, -70, 34, fill("#c88a5a")); c.drawCircle(0, -70, 34, stroke(LINE, 3))
                cel(c, rrect(-44, -36, 88, 100, 30), col, lw=3, rim=False)
                draw_text(c, lab, 0, 110, 34, "#5a3320", weight=800)
                c.restore()
                if i < 3:
                    arrow(c, x + 60, 880, x + 230, 880, color="#8a4b22", w=6, progress=clamp01(kk * 2 - 1))
        cb = clamp01(mk * 4 - 4)
        if cb > 0:
            chocolate_bar(c, 1300, 860, 220 * ease_out_back(cb), 100 * ease_out_back(cb), kind="milk", wrapper=False)
    label_pill(c, "munca multor oameni", 640, 700, 48, appear=ctx.ap(53, "oameni"), bg="#fff3c4")
    bar(c, ctx, 0, -10)


def sh_s7_journal(c, ctx, t):
    """Andrei writes in his journal."""
    c.drawRect(skia.Rect(0, 0, W, H), grad_paint(lin_grad((0, 0), (0, H), ["#cfe6c8", "#9ac08a"])))
    journal_page(c, 360, 180, 1200, 760)
    k = eramp(ctx.T, ctx.at(54) - 0.2, 3.0)
    # left page doodles
    if k > 0.05:
        cocoa_tree(c, 560, 760, 380 * min(1, k * 3), seed=4, detail=0.5, lw=2, pods=[("yellow", 0.25, 1)])
    if k > 0.4:
        cocoa_pod(c, 820, 560, 160, angle=-60, color="orange", lw=2.4)
    draw_text(c, "Plantația", 660, 280, 48, "#5a3320", weight=800, name="Nunito")
    # right page: thank-you note
    lines = ("Mulțumesc,", "fermierilor!")
    for i, s in enumerate(lines):
        kk = clamp01((k - 0.3 - i * 0.25) * 3)
        if kk > 0:
            c.save(); c.clipRect(skia.Rect(1000, 320 + i * 90, 1000 + 520 * kk, 420 + i * 90))
            draw_text(c, s, 1010, 400 + i * 90, 64, "#2f4c7e", weight=800, name="Nunito", align="left")
            c.restore()
    if k > 0.8:
        heart(c, 1360, 680, 70)
    # pencil
    px = 1010 + 480 * clamp01(k * 1.2)
    c.save(); c.translate(px, 450 + 60 * math.sin(ctx.T * 9) * (k < 1)); c.rotate(35)
    cel(c, rrect(-12, -170, 24, 170, 6), "#ffc93a", lw=2.6, rim=False)
    c.drawPath(poly([(-12, 0), (12, 0), (0, 34)]), fill("#e8c8a0")); c.drawPath(poly([(-12, 0), (12, 0), (0, 34)]), stroke(LINE, 2))
    c.restore()


# =====================================================================================================
# SCENE 8 – fermentation
# =====================================================================================================
def sh_s8_taste(c, ctx, t):
    cam = cam_lerp({"x": 0, "zoom": 1.2}, {"x": 0, "zoom": 1.26}, ramp(t, 0, 10))
    plantation(c, t=ctx.T, cam=cam, rays=1.0)
    layer(c, cam, 1.0)
    G = 1070
    taste = ctx.at(57)
    atr = Track([(ctx.at(55), dict(armR=(50, 120), handR="hold", look=(0.4, 0.3), expr="think", brows=0.6)),
                 (ctx.at(56, "Gustă") - 0.1, dict(armR=(80, 150), handR="hold", look=(0.0, 0.2), expr=None, brows=0.6)),
                 (taste - 0.2, dict(armR=(20, 30), handR="open", armL=(20, 30), expr="bitter", brows=-0.4, smile=-0.6)),
                 (ctx.at(58) + 0.4, dict(armR=(14, 20), expr=None, brows=0.2, smile=0.2))])
    pa = act(ctx, "Andrei", base=dict(turn=0.45, smile=0.5), track=atr, listen_to="Pedro")
    A_TRV.draw(c, 680, G, 1.3, pa)
    if ctx.T < taste - 0.2:
        hx, hy = A_TRV.hand_pos(680, G, 1.3, pa, "R")
        cocoa_bean(c, hx, hy - 12, 20, stage="pulp")
    ptr = Track([(ctx.at(56), dict(expr="laugh", smile=1.0, armR=(40, 120), handR="open")),
                 (ctx.at(56, "Gustă"), dict(expr=None, smile=0.9, armR=(70, 40), handR="hold")),
                 (ctx.at(58), dict(armR=(60, 110), handR="open", smile=0.6))])
    pp = act(ctx, "Pedro", base=dict(turn=-0.45, smile=0.8), track=ptr, listen_to="Andrei")
    PEDRO.draw(c, 1220, G, 1.0, pp)
    c.restore()
    scene_title(c, t, "8. Fermentarea", t0=0.3, dur=2.6)
    k = ctx.ap(55, "gust", 0.5) * (1 - ctx.ap(56, "Încă", 0.4))
    if k > 0:
        thought_bubble(c, 540, 220, 300, 220, appear=k, tail=(620, 420))
        chocolate_bar(c, 540, 220, 200, 90, kind="milk", wrapper=False)
        draw_text(c, "?", 680, 250, 90, "#c8473a", weight=800)
    label_pill(c, "Încă nu!", 1560, 300, 56, appear=ctx.ap(56, "Încă") * (1 - ctx.ap(57, None, 0.4)), bg="#ffe7c4")
    label_pill(c, "Puah! E amară!", 620, 230, 60, appear=ctx.ap(57, "Puah"), bg="#fde3e0", border="#c0392b")
    k2 = ctx.ap(58, "amare", 0.5)
    if k2 > 0:
        label_pill(c, "boabe proaspete:", 1620, 260, 46, appear=k2, bg="#fff3c4")
        label_pill(c, "amare", 1620, 360, 48, appear=k2)
        label_pill(c, "nu miros a ciocolată", 1620, 460, 44, appear=ctx.ap(58, "miros"))
    bar(c, ctx, 1, ctx.at(58) - 0.2)


def ferment_bg(c, ctx, cam):
    plantation(c, t=ctx.T, cam=cam, rays=0.5)
    layer(c, cam, 0.9)
    storehouse(c, 1500, 860, 700, 360)
    c.restore()


def sh_s8_boxes(c, ctx, t):
    """beans in wooden boxes or heaps, covered with banana leaves."""
    cam = {"x": 0, "zoom": 1.05}
    ferment_bg(c, ctx, cam)
    layer(c, cam, 1.0)
    bk = ctx.ap(58, "lăzi", 0.6)
    leaves = eramp(ctx.T, ctx.at(58, "acoperim") - 0.1, 1.4)
    for i, x in enumerate((420, 820)):
        kk = clamp01(bk * 2 - i)
        if kk > 0:
            wooden_box(c, x, 1000, 360, 220 * ease_out_back(kk), fill_k=0.8, stage="pulp", leaves=leaves, seed=i + 2)
    hk = ctx.ap(58, "grămezi", 0.6)
    if hk > 0:
        heap = catmull([(1180, 1000), (1260, 900 + 60 * (1 - hk)), (1420, 870 + 80 * (1 - hk)), (1580, 900 + 60 * (1 - hk)),
                        (1660, 1000)], tension=0.4)
        cel(c, heap, "#efe6d4", lw=2.6, sdist=16)
        if leaves > 0:
            for k in range(5):
                f = clamp01(leaves * 5 - k)
                if f > 0:
                    leaf(c, 1200 + k * 90, 900 - (1 - f) * 120 + abs(k - 2) * 18, 260, -20 + k * 10, color="#5f9a3a",
                         width=0.38, lw=2)
    c.restore()
    bar(c, ctx, 1, -10)
    label_pill(c, "fermentarea", 960, 180, 60, appear=ctx.ap(58, "fermentat"), bg="#fff3c4")
    label_pill(c, "lăzi de lemn", 620, 640, 50, appear=bk)
    label_pill(c, "grămezi", 1420, 660, 50, appear=hk)
    label_pill(c, "frunze de bananier", 960, 320, 50, appear=ctx.ap(58, "frunze"), bg="#e8f6e0", border="#3f8a3a")


def sh_s8_days(c, ctx, t):
    """5–7 days; the beans warm up by themselves, turn brown and gain flavour and aroma."""
    paper_bg(c, "#f4ead6", "#e2cca6")
    t0 = ctx.at(58, "Le lăsăm")
    days = eramp(ctx.T, t0 + 0.4, ctx.at(58, "Boabele") - t0 - 0.4) * 7
    calendar(c, 400, 380, 1.2, days, total=7, title="zile", appear=ctx.ap(58, "zile"))
    label_pill(c, "5–7 zile", 400, 650, 60, appear=ctx.ap(58, "cinci"), bg="#fff3c4")
    warm = ctx.ap(58, "încălzesc", 1.2)
    brown = eramp(ctx.T, ctx.at(58, "maronii") - 0.6, 1.4)
    st = "pulp" if brown < 0.33 else ("mid" if brown < 0.7 else "fermented")
    wooden_box(c, 1180, 860, 560, 300, fill_k=0.85, stage=st, leaves=1.0 - ctx.ap(58, "maronii", 0.6), t=ctx.T,
               steam=warm, seed=9)
    if warm > 0:
        icon_thermo(c, 1620, 600, 100, level=0.3 + 0.6 * warm)
        label_pill(c, "se încălzesc singure", 1180, 380, 48, appear=warm)
    if ctx.ap(58, "maronii") > 0:
        for i, s in enumerate(("pulp", "fermented")):
            cocoa_bean(c, 420 + i * 220, 860, 50, stage=s)
        arrow(c, 470, 860, 590, 860, color="#8a4b22", w=8)
        label_pill(c, "se fac maronii", 1180, 480, 48, appear=ctx.ap(58, "maronii"), bg="#f4e0c8")
    ak = ctx.ap(58, "aromă", 0.6)
    if ak > 0:
        aroma(c, 1180, 520, ctx.T, ak, col="#a8703a")
        label_pill(c, "gust și aromă", 1560, 300, 50, appear=ctx.ap(58, "gust"), bg="#ffe7c4")
    bar(c, ctx, 1, -10)


# =====================================================================================================
# SCENE 9 – drying
# =====================================================================================================
def sun_yard(c, ctx, cam, dark=0.0):
    sky(c, mix("#8ac8f0", "#8a9aa8", dark), mix("#cfe8f4", "#b8c0c8", dark), mix("#e8f2e0", "#c8ccc0", dark))
    if dark < 0.9:
        icon_sun(c, 1700, 140 - 200 * dark, 80, ctx.T)
    layer(c, cam, 0.4)
    rnd = random.Random(3)
    for k in range(20):
        c.drawCircle(-100 + k * 110, 600 - rnd.uniform(0, 100), rnd.uniform(80, 130), fill(mix("#4f8a3a", "#9aa8a0", dark * 0.6)))
    for x in (200, 1650):
        banana_plant(c, x, 720, 520, seed=x, col="#5f9a3a")
    c.drawRect(skia.Rect(-300, 640, W + 300, 1400), fill(mix("#b89a5a", "#8a8070", dark * 0.5)))
    c.restore()


def sh_s9_dry(c, ctx, t):
    cam = cam_lerp({"x": 0, "zoom": 1.0}, {"x": 0, "zoom": 1.08}, ramp(t, 0, 10))
    sun_yard(c, ctx, cam)
    layer(c, cam, 1.0)
    drying_table(c, 560, 900, 760, beans="mixed", seed=3)
    drying_table(c, 1340, 960, 760, beans="mixed", seed=4)
    turn = ctx.ap(59, "întoarcem", 0.3)
    sw = math.sin(ctx.T * 3.0) * turn
    pp = act(ctx, "Pedro", base=dict(turn=-0.4, armR=(70 + 15 * sw, 60), handR="fist", armL=(60, 70), handL="fist"))
    PEDRO.draw(c, 1700, 1070, 0.95, pp)
    hx, hy = PEDRO.hand_pos(1700, 1070, 0.95, pp, "R")
    rake(c, hx, hy - 40, 1.2, angle=55 + 10 * sw)
    c.restore()
    scene_title(c, t, "9. Uscarea", t0=0.3, dur=2.6)
    label_pill(c, "la soare", 1500, 150, 52, appear=ctx.ap(59, "soare"), bg="#fff3c4")
    label_pill(c, "le întoarcem des", 1100, 300, 50, appear=ctx.ap(59, "întoarcem"))
    calendar(c, 330, 280, 0.9, eramp(ctx.T, ctx.at(59, "Durează"), 1.6) * 7, total=7, title="o săptămână",
             appear=ctx.ap(59, "săptămână"))
    bar(c, ctx, 2, ctx.T - t + 3.6)


def sh_s9_rain(c, ctx, t):
    cam = {"x": 0, "zoom": 1.06}
    dark = eramp(ctx.T, ctx.at(60, "norii") - 0.2, 1.2)
    sun_yard(c, ctx, cam, dark * 0.8)
    for i in range(4):
        x = -300 + i * 560 + 420 * dark
        cloud(c, x, 140 + (i % 2) * 40, 150, col=mix("#ffffff", "#8a96a8", dark), a=int(240 * dark))
    rain = ctx.ap(60, "plouă", 0.8)
    layer(c, cam, 1.0)
    drying_table(c, 860, 960, 1100, beans="dried", seed=5)
    cover = eramp(ctx.T, ctx.at(60, "acoperim") - 0.2, 1.4)
    tarp(c, 310, 1410, 790, cover, ctx.T)
    str_ = Track([(ctx.at(60), dict(armR=(150, 40), handR="point", look=(0.2, -0.8), brows=0.8)),
                  (ctx.at(60, "Bunicule") - 0.1, dict(armR=(120, 120), handR="open", armL=(120, 120), handL="open", brows=1.0,
                                                    turn=0.6)),
                  (ctx.at(60, "acoperim") - 0.2, dict(armR=(80, 60), handR="fist", armL=(80, 60), handL="fist", turn=0.5))])
    ps = act(ctx, "Sofia", base=dict(turn=0.3, smile=0.7), track=str_)
    SOFIA.draw(c, 300 + 80 * cover, 1080, 1.2, ps)
    pp = act(ctx, "Pedro", base=dict(turn=-0.4, smile=0.6, armR=(80, 60), handR="fist", armL=(80, 60), handL="fist"),
             listen_to="Sofia")
    PEDRO.draw(c, 1560 - 120 * cover, 1080, 0.95, pp)
    c.restore()
    if rain > 0:
        rnd = random.Random(9)
        for k in range(int(240 * rain)):
            x = (rnd.uniform(-100, 2100) + ctx.T * 120) % 2100 - 100
            y = (rnd.uniform(0, 1200) + ctx.T * 1300 * rnd.uniform(0.8, 1.2)) % 1200 - 100
            c.drawLine(x, y, x - 6, y + 34, stroke("#dfefff", 2, int(160 * rain)))
    label_pill(c, "Bunicule, plouă!", 480, 380, 56, appear=ctx.ap(60, "Bunicule"), bg="#e3f0ff", border="#4a7ab0")
    label_pill(c, "le acoperim împreună", 1160, 560, 50, appear=ctx.ap(60, "acoperim"))
    bar(c, ctx, 2, -10)


def sh_s9_beans(c, ctx, t):
    paper_bg(c, "#f4ead6", "#e2cca6")
    k = ctx.ap(61, "boabele", 0.6)
    rnd = random.Random(2)
    for i in range(14):
        if k > 0:
            cocoa_bean(c, 520 + (i % 5) * 80 + rnd.uniform(-10, 10), 420 + (i // 5) * 90, 34 * ease_out_back(min(1, k)),
                       stage="dried", angle=rnd.uniform(-40, 40))
    hk = ctx.ap(61, "alune", 0.6)
    if hk > 0:
        draw_text(c, "≈", 1020, 520, 140, "#c0532a", weight=800)
        for i in range(5):
            hazelnut(c, 1240 + (i % 3) * 110, 440 + (i // 3) * 110, 1.1 * ease_out_back(min(1, hk)))
    label_pill(c, "boabe uscate", 700, 220, 54, appear=k, bg="#fff3c4")
    label_pill(c, "ca niște alune mici", 1360, 220, 54, appear=hk)
    mk = ctx.ap(61, "miros", 0.8)
    if mk > 0:
        aroma(c, 700, 330, ctx.T, mk, col="#8a5a32")
        label_pill(c, "miros mai bun", 700, 780, 52, appear=mk, bg="#ffe7c4")
    pa = act(ctx, "Andrei", base=dict(turn=-0.4, smile=1.0, brows=0.7, armR=(40, 110), handR="open"))
    A_TRV.draw(c, 1650, 1230, 1.35, pa)
    bar(c, ctx, 2, -10)


def sh_s9_sacks(c, ctx, t):
    """dry beans in big jute sacks, kept in a dry place: ready to go."""
    cam = cam_lerp({"x": 0, "zoom": 1.0}, {"x": 0, "zoom": 1.06}, ramp(t, 0, 8))
    sun_yard(c, ctx, cam)
    layer(c, cam, 0.9)
    storehouse(c, 1300, 900, 900, 460)
    c.restore()
    layer(c, cam, 1.0)
    sk = ctx.ap(62, "saci", 0.4)
    n = int(clamp01((ctx.T - ctx.at(62, "saci")) / 4.0) * 8) if sk > 0 else 0
    spots = [(980, 1000), (1120, 1000), (1260, 1000), (1400, 1000), (1050, 900), (1190, 900), (1330, 900), (1190, 800)]
    for i in range(n):
        x, y = spots[i]
        jute_sack(c, x, y, 0.7, tilt=(i % 3 - 1) * 4, label="cacao" if i == n - 1 else None)
    jute_sack(c, 520, 1030, 1.0, tied=False)
    pa = act(ctx, "Andrei", base=dict(turn=0.5, smile=0.9), listen_to="Pedro")
    A_TRV.draw(c, 250, 1080, 1.1, pa)
    pp = act(ctx, "Pedro", base=dict(turn=0.4, smile=0.8, armR=(60, 100), handR="hold", armL=(60, 100), handL="hold"))
    PEDRO.draw(c, 720, 1070, 0.95, pp)
    c.restore()
    label_pill(c, "saci mari de iută", 500, 600, 50, appear=sk, pointer=(505, 930))
    label_pill(c, "loc uscat", 1300, 280, 52, appear=ctx.ap(62, "uscat"), bg="#fff3c4")
    label_pill(c, "Gata de drum!", 960, 160, 64, appear=ctx.ap(62, "gata"), bg="#ffe7c4")
    bar(c, ctx, 2, -10)


# =====================================================================================================
# SCENE 10 – transport
# =====================================================================================================
def road_bg(c, ctx, cam):
    sky(c, "#8ac8f0", "#cfe8f4", "#e8f2e0")
    cloud(c, 400 - (ctx.T * 6) % 600, 150, 110)
    cloud(c, 1500 - (ctx.T * 4) % 600, 220, 90)
    layer(c, cam, 0.3)
    rnd = random.Random(8)
    for k in range(24):
        c.drawCircle(-300 + k * 120, 620 - rnd.uniform(0, 120), rnd.uniform(90, 150), fill("#5f9a4a"))
    c.drawRect(skia.Rect(-600, 620, W + 600, 1400), fill("#8aa84a"))
    c.restore()
    layer(c, cam, 0.7)
    c.drawRect(skia.Rect(-2000, 880, W + 4000, 1020), fill("#6a6a6a"))
    for k in range(-20, 40):
        c.drawLine(k * 160, 950, k * 160 + 80, 950, stroke("#f4efe6", 6))
    c.restore()


def sh_s10_truck(c, ctx, t):
    t_go = ctx.at(63, "duși") - 0.4
    drive = max(0.0, ctx.T - t_go)
    cam = {"x": -drive * 60, "zoom": 1.0}
    road_bg(c, ctx, cam)
    layer(c, cam, 0.7)
    load = int(clamp01((ctx.T - ctx.at(63) + 0.3) / 2.6) * 8)
    tx = 900 + drive * 260
    if drive == 0:
        jute_sack(c, 400, 990, 0.6)
        pw = act(ctx, "w2", base=dict(turn=0.5, armL=(30, 110), handL="hold", armR=(30, 110), handR="hold"))
        W2.draw(c, 560, 1000, 0.9, pw)
        hl = W2.hand_pos(560, 1000, 0.9, pw, "L")
        hr = W2.hand_pos(560, 1000, 0.9, pw, "R")
        jute_sack(c, max(hl[0], hr[0]) + 30, (hl[1] + hr[1]) / 2 + 40, 0.42)
    truck(c, tx, 1000, 1.0, ctx.T, facing=1, cargo=load, moving=1.0 if drive > 0 else 0.0)
    c.restore()
    scene_title(c, t, "10. Transportul", t0=0.3, dur=2.6)
    label_pill(c, "camion", 960, 300, 56, appear=ctx.ap(63, "camioane"), bg="#fff3c4")
    pk = ctx.ap(63, "port", 0.6)
    if pk > 0:
        label_pill(c, "spre port →", 1500, 420, 56, appear=pk, bg="#e3f0ff", border="#4a7ab0")
    bar(c, ctx, 3, ctx.T - t + 3.6)


def port_bg(c, ctx, cam):
    sky(c, "#8ac8f0", "#cfe8f4", "#e8f0f4")
    cloud(c, 300 + ctx.T * 5 % 400, 140, 110)
    layer(c, cam, 0.25)
    for k in range(5):
        x = 200 + k * 380
        c.drawPath(rrect(x, 520, 160, 120, 4), fill("#a8b8c8"))
    c.restore()
    layer(c, cam, 0.5)
    c.drawRect(skia.Rect(-600, 600, W + 600, 1400), fill("#2f7fb0"))
    waves(c, 640, ctx.T, col="#4a98c8", n=3, amp=6, a=180)
    c.restore()


def sh_s10_port(c, ctx, t):
    cam = cam_lerp({"x": 0, "zoom": 1.0}, {"x": -60, "zoom": 1.05}, ramp(t, 0, 12))
    port_bg(c, ctx, cam)
    layer(c, cam, 0.8)
    stack = 0.5 + 0.5 * eramp(ctx.T, ctx.at(63, "urcă"), 3)
    cargo_ship(c, 1250, 800, 1.0, ctx.T, facing=1, stack=stack)
    # dock
    c.drawRect(skia.Rect(-600, 880, 760, 1400), fill("#9a9a90"))
    c.drawLine(-600, 882, 760, 882, stroke(LINE, 4))
    lift = eramp(ctx.T, ctx.at(63, "macarale"), 3.0)
    sw = clamp01((lift - 0.3) / 0.6)
    hy = 0.95 - 0.7 * math.sin(math.pi * clamp01(lift)) * 0.8
    crane(c, 520, 880, 1.0, swing=0.25 + 0.6 * sw, hook_y=hy, load="net", t=ctx.T)
    truck(c, 180, 1000, 0.7, ctx.T, cargo=4)
    c.restore()
    label_pill(c, "portul", 300, 220, 54, appear=ctx.ap(63, "Acolo"), bg="#e3f0ff", border="#4a7ab0")
    label_pill(c, "macara uriașă", 700, 230, 54, appear=ctx.ap(63, "macarale"), bg="#fff3c4")
    label_pill(c, "vapor", 1480, 380, 56, appear=ctx.ap(63, "vapoare"), bg="#fff3c4")
    calendar(c, 1700, 220, 0.7, eramp(ctx.T, ctx.at(64, "câteva"), 1.5) * 4, total=4, title="săptămâni",
             appear=ctx.ap(64, "săptămâni"))
    label_pill(c, "câteva săptămâni pe mare", 1340, 520, 46, appear=ctx.ap(64, "săptămâni", delay=0.3))
    label_pill(c, "Drum bun, boabelor!", 960, 960, 56, appear=ctx.ap(64, "Drum"), bg="#ffe7c4")
    bar(c, ctx, 3, -10)


def sh_s10_bye(c, ctx, t):
    cam = {"x": 0, "zoom": 1.0}
    port_bg(c, ctx, cam)
    layer(c, cam, 0.7)
    cargo_ship(c, 1500, 760, 0.9, ctx.T, stack=1.0)
    c.drawRect(skia.Rect(-600, 900, W + 600, 1400), fill("#9a9a90"))
    c.drawLine(-600, 902, W + 600, 902, stroke(LINE, 4))
    c.restore()
    layer(c, cam, 1.0)
    G = 1090
    wave_s = ctx.T > ctx.at(65) - 0.2
    ps = act(ctx, "Sofia", base=dict(turn=0.4, smile=1.0, armR=(150, 40) if wave_s else (20, 20), handR="wave"),
             listen_to="Andrei")
    SOFIA.draw(c, 760, G, 1.25, ps)
    pp = act(ctx, "Pedro", base=dict(turn=0.4, smile=1.0, armR=(150, 40), handR="wave"), listen_to="Andrei")
    PEDRO.draw(c, 400, G, 0.95, pp)
    atr = Track([(ctx.at(66), dict(armR=(60, 120), handR="open", armL=(60, 120), handL="open", smile=1.0, brows=0.6)),
                 (ctx.at(66, "Mulțumesc") - 0.1, dict(armR=(150, 40), handR="wave", armL=(10, 10)))])
    pa = act(ctx, "Andrei", base=dict(turn=-0.5, smile=1.0), track=atr, listen_to="Sofia")
    A_TRV.draw(c, 1240, G, 1.25, pa)
    c.restore()
    label_pill(c, "Drum bun, Andrei!", 760, 320, 54, appear=ctx.ap(65, "Drum") * (1 - ctx.ap(66, None, 0.4)),
               bg="#ffe7c4")
    label_pill(c, "Mulțumesc!", 1240, 300, 60, appear=ctx.ap(66, "Mulțumesc"), bg="#fff3c4")
    k = ctx.ap(66, "niciodată", 0.6)
    if k > 0:
        heart(c, 1000, 520, 60 * ease_out_back(min(1, k)))
    bar(c, ctx, 3, -10)


def sh_s10_route(c, ctx, t):
    """ship route: Guayaquil (Pacific) → Panama Canal → Atlantic → Belgium (Antwerp)."""
    t_end = ctx.hold_range("map_belgium")[1]
    dur = t_end - (ctx.T - t)
    cam0, cam1 = (-60, 15, 1.6), (-35, 25, 1.25)
    cam = map_cam_lerp(cam0, cam1, eramp(t, 0, dur - 1.0))
    MAP.draw(c, cam, highlight=(("ECU", "#e0c030", 0.9 * (1 - ramp(t, dur - 2.5, 1.0))), ("BEL", "#e0a030", ramp(t, dur - 2.2, 0.8))),
             equator=0.5, t=ctx.T)
    f = eramp(t, 0.6, dur - 2.4)
    head, tan = MAP.route(c, ROUTE_SHIP, cam, max(0.01, f), color="#2f4c7e")
    c.save(); c.translate(head[0], head[1] - 10)
    cargo_ship(c, 0, 0, 0.14, ctx.T, facing=1 if tan[0] >= 0 else -1)
    c.restore()
    x0, y0 = map_pt(*CITIES["Guayaquil"], cam)
    pin(c, x0, y0, ramp(t, 0.1, 0.4), col="#c0392b")
    label_pill(c, "Ecuador", x0 + 150, y0 + 40, 40, appear=ramp(t, 0.1, 0.4))
    label_pill(c, "Oceanul Pacific", *map_pt(-102, -12, cam), 42, appear=ramp(t, 0.6, 0.4), bg="#e3f0ff", border="#4a7ab0")
    px, py = map_pt(-79.7, 9.1, cam)
    label_pill(c, "Canalul Panama", px - 220, py - 70, 40, appear=clamp01((f - 0.18) * 8), pointer=(px, py))
    label_pill(c, "Oceanul Atlantic", *map_pt(-42, 28, cam), 46, appear=max(ctx.ap(66, "Atlantic"), clamp01((f - 0.45) * 6)),
               bg="#e3f0ff", border="#4a7ab0")
    label_pill(c, "Europa", *map_pt(10, 52, cam), 48, appear=ctx.ap(66, "Europa") * (1 - ramp(t, dur - 1.9, 0.4)))
    bx, by = map_pt(*CITIES["Antwerpen"], cam)
    pin(c, bx, by, ramp(t, dur - 1.6, 0.4), col="#2f8a4a")
    label_pill(c, "Belgia", bx + 10, by - 90, 44, appear=ramp(t, dur - 1.5, 0.4))
    passport_stamp(c, "Belgia", W - 300, H - 260, 260, appear=ramp(t, dur - 1.2, 0.5), color="#2f4c7e", rot=-10)
    k = ctx.ap(66, "Următoarea", 0.5)
    if card(c, 400, 170, 640, 200, appear=k):
        draw_text(c, "Următoarea oprire:", 0, -20, 44, "#5a3320", weight=800)
        draw_text(c, "fabrica de ciocolată!", 0, 50, 50, "#c0532a", weight=800)
        c.restore()


# =====================================================================================================
def build():
    from .director import Ctx
    c0 = Ctx(0)
    a = c0.at
    S = []
    p0, p1 = c0.hold_range("part2")
    S.append(Shot(p0, p1, sh_part2, "part2 card"))
    S.append(Shot(p1, a(38, "Acesta") - 0.2, sh_s5_welcome, "s5 welcome", fade_in=0.6))
    S.append(Shot(a(38, "Acesta") - 0.2, a(39) - 0.3, sh_s5_tree, "s5 tree", fade_in=0.4))
    S.append(Shot(a(39) - 0.3, a(40, "Au frunze") - 0.2, sh_s5_tall, "s5 tall", fade_in=0.4))
    S.append(Shot(a(40, "Au frunze") - 0.2, a(40, "Un arbore") - 0.2, sh_s5_shade, "s5 shade", fade_in=0.4))
    S.append(Shot(a(40, "Un arbore") - 0.2, a(40, "Uite florile") - 0.2, sh_s5_young, "s5 young", fade_in=0.4))
    S.append(Shot(a(40, "Uite florile") - 0.2, a(42) - 0.2, sh_s5_flowers, "s5 flowers", fade_in=0.4))
    S.append(Shot(a(42) - 0.2, a(42, "Arborele are") - 0.2, sh_s5_pods, "s5 pods", fade_in=0.4))
    S.append(Shot(a(42, "Arborele are") - 0.2, a(43) - 0.3, sh_s5_needs, "s5 needs", fade_in=0.4))
    S.append(Shot(a(43) - 0.3, a(45) - 0.2, sh_s6_pod, "s6 pod", fade_in=0.5))
    S.append(Shot(a(45) - 0.2, a(45, "Hai să") - 0.2, sh_s6_size, "s6 size", fade_in=0.4))
    S.append(Shot(a(45, "Hai să") - 0.2, a(48) - 0.2, sh_s6_open, "s6 open", fade_in=0.4))
    S.append(Shot(a(48) - 0.2, a(49) - 0.3, sh_s6_count, "s6 count", fade_in=0.4))
    S.append(Shot(a(49) - 0.3, a(49, "Recoltarea") - 0.2, sh_s7_ripe, "s7 ripe", fade_in=0.5))
    S.append(Shot(a(49, "Recoltarea") - 0.2, a(50) - 0.3, sh_s7_cut, "s7 cut", fade_in=0.4))
    S.append(Shot(a(50) - 0.3, a(52) - 0.3, sh_s7_open, "s7 open", fade_in=0.4))
    S.append(Shot(a(52) - 0.3, a(53) - 0.3, sh_s7_kids, "s7 kids", fade_in=0.4))
    S.append(Shot(a(53) - 0.3, a(54) - 0.3, sh_s7_fair, "s7 fair", fade_in=0.4))
    S.append(Shot(a(54) - 0.3, a(55) - 0.3, sh_s7_journal, "s7 journal", fade_in=0.4))
    S.append(Shot(a(55) - 0.3, a(58, "Mai întâi") - 0.2, sh_s8_taste, "s8 taste", fade_in=0.5))
    S.append(Shot(a(58, "Mai întâi") - 0.2, a(58, "Le lăsăm") - 0.2, sh_s8_boxes, "s8 boxes", fade_in=0.4))
    S.append(Shot(a(58, "Le lăsăm") - 0.2, a(59) - 0.3, sh_s8_days, "s8 days", fade_in=0.4))
    S.append(Shot(a(59) - 0.3, a(60) - 0.3, sh_s9_dry, "s9 dry", fade_in=0.5))
    S.append(Shot(a(60) - 0.3, a(61) - 0.3, sh_s9_rain, "s9 rain", fade_in=0.4))
    S.append(Shot(a(61) - 0.3, a(62) - 0.3, sh_s9_beans, "s9 beans", fade_in=0.4))
    S.append(Shot(a(62) - 0.3, a(63) - 0.3, sh_s9_sacks, "s9 sacks", fade_in=0.4))
    S.append(Shot(a(63) - 0.3, a(63, "Acolo") - 0.2, sh_s10_truck, "s10 truck", fade_in=0.5))
    S.append(Shot(a(63, "Acolo") - 0.2, a(65) - 0.3, sh_s10_port, "s10 port", fade_in=0.4))
    S.append(Shot(a(65) - 0.3, a(66, "Acum plec") - 0.3, sh_s10_bye, "s10 bye", fade_in=0.4))
    S.append(Shot(a(66, "Acum plec") - 0.3, c0.hold_range("map_belgium")[1], sh_s10_route, "s10 route", fade_in=0.5))
    return S
