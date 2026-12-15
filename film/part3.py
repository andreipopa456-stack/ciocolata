"""PART III – Belgium and the chocolate factory (scenes 11–18)."""
import math, random
import skia
from .gfx import (W, H, C, mix, darker, lighter, catmull, poly, ellipse, rrect, capsule, union, diff, fill, stroke, cel,
                  lin_grad, rad_grad, grad_paint, blurred, LINE, draw_text, ease, ease_out_back, noise_paint, lerp,
                  soft_light)
from .director import Shot, Track, act
from .characters import Andrei, Marie, Extra
from .envs import layer, sky, factory, roaster, conveyor, melanger, to_screen
from .world import label_pill, passport_stamp, arrow, progress_bar, draw_flag, ROUTE_BE_RO, CITIES
from .props import cocoa_bean, chocolate_bar, cloud
from .props2 import *
from .props3 import jute_sack, calendar, hazelnut, coins, truck, warning, aroma
from .props4 import *
from .common import *
from .part1 import A_TRV

A_FAC = Andrei("F")
MARIE = Marie()
MARIE.gloved = True
G = 1060          # ground line for full figures in the factory
M_BASE = dict(turn=-0.4, look=(-0.6, 0), smile=0.8)
A_BASE = dict(turn=0.45, look=(0.6, 0), smile=0.7)


def bar(c, ctx, stage, t0, appear=None):
    a = ramp(ctx.T, t0, 0.5) if appear is None else appear
    if a > 0:
        progress_bar(c, stage, x=360, y=34, w=1200, highlight_pulse=ctx.T, alpha=a)


def stage_of(ctx, steps):
    """steps = [(time, stage), ...] → current stage index."""
    st = steps[0][1]
    for tt, s in steps:
        if ctx.T >= tt:
            st = s
    return st


def worker(seed, top="#fbfbf8"):
    return Extra(seed=seed, adult=True, palette="europe" if False else "ghana", outfit=(top, "#3d4a63"))


def hall(c, ctx, cam, dim=0.0):
    factory(c, t=ctx.T, cam=cam)


def two(c, ctx, cam, mtr=None, atr=None, mx=1240, ax=720, ms=1.0, asc=1.08, andrei=None, mbase=None, abase=None):
    layer(c, cam, 1.0)
    pm = act(ctx, "Marie", base=mbase or M_BASE, track=mtr, listen_to="Andrei")
    pa = act(ctx, "Andrei", base=abase or A_BASE, track=atr, listen_to="Marie")
    MARIE.draw(c, mx, G, ms, pm)
    (andrei or A_FAC).draw(c, ax, G, asc, pa)
    c.restore()
    return pm, pa


# =====================================================================================================
# SCENE 11 – Belgium, Brussels, the factory entrance
# =====================================================================================================
def sh_s11_map(c, ctx, t):
    cam = map_cam_lerp((-5, 46, 2.4), (6, 49, 5.0), eramp(t, 0, 4.0))
    MAP.draw(c, cam, highlight=(("BEL", "#e0a030", 1.0),), equator=0.0, t=ctx.T)
    label_pill(c, "Europa", *map_pt(24, 58, cam), 58, appear=ctx.ap(67, "Europei"))
    x, y = map_pt(4.6, 50.6, cam)
    label_pill(c, "Belgia", x - 40, y - 170, 56, appear=ctx.ap(67, "Belgia"), pointer=(x, y - 20), bg="#fff3c4")
    label_pill(c, "o țară mică", x + 300, y - 260, 46, appear=ctx.ap(67, "mică"))
    k = ctx.ap(67, "vestul", 0.6)
    arrow(c, x + 420, y + 40, x + 80, y + 10, color="#c0532a", w=12, progress=k, bend=0.1)
    label_pill(c, "vestul Europei", x + 520, y + 110, 44, appear=k)
    bx, by = map_pt(*CITIES["Bruxelles"], cam)
    kb = ctx.ap(67, "Bruxelles", 0.5)
    if kb > 0:
        star_shape_(c, bx, by, 22 * ease_out_back(min(1, kb)))
        label_pill(c, "Bruxelles – capitala", bx - 330, by + 120, 46, appear=kb, pointer=(bx, by + 10), bg="#ffe7c4")
    passport_stamp(c, "Belgia", W - 260, H - 230, 230, appear=1.0, color="#2f4c7e", rot=-8)
    scene_title(c, ctx.T - ctx.at(67), "11. A treia destinație: Belgia, Europa")


def star_shape_(c, x, y, r):
    from .world import star_shape
    star_shape(c, x, y, r * 1.3, "#5a3320")
    star_shape(c, x, y, r, "#e8b030")


def sh_s11_flag(c, ctx, t):
    c.drawRect(skia.Rect(0, 0, W, H), grad_paint(lin_grad((0, 0), (0, H), ["#7fb6e6", "#cfe6f6", "#f4ecd8"])))
    cloud(c, 1500 - t * 6, 170, 120, a=220)
    fx, fy, fw = 560, 230, 640
    fh = fw * 13 / 15
    draw_flag(c, "BE", fx, fy, fw, t=ctx.T, pole_h=880)
    for i, (key, txt) in enumerate((("negru", "negru"), ("galben", "galben"), ("roșu", "roșu"))):
        px = fx + fw * (i + 0.5) / 3
        label_pill(c, txt, px, fy + fh + 110 + (i % 2) * 70, 50, appear=ctx.ap(67, key), pointer=(px, fy + fh - 60))
    k = ctx.ap(67, "verticale", 0.6)
    if k > 0:
        for i in range(3):
            xx = fx + fw * (i + 0.5) / 3
            arrow(c, xx, fy - 10, xx, fy + 130, color="#ffffff", w=8, progress=k)
        label_pill(c, "3 dungi verticale", fx + fw + 330, fy + 120, 50, appear=k, bg="#fff3c4")


def sh_s11_square(c, ctx, t):
    cam = cam_lerp({"x": -40, "zoom": 1.08, "y": -20}, {"x": 30, "zoom": 1.14, "y": -30}, ramp(t, 0, 12))
    brussels_square(c, t=ctx.T, cam=cam)
    mtr = Track([(ctx.at(68), dict(armR=(150, 40), handR="wave", smile=1.0, brows=0.6)),
                 (ctx.at(68, "Eu") - 0.1, dict(armR=(40, 120), handR="open", armL=(8, 10))),
                 (ctx.at(68, "Belgia") - 0.1, dict(armR=(110, 30), armL=(110, 30), handR="open", handL="open", brows=0.8))])
    atr = Track([(ctx.at(68), dict(armR=(140, 40), handR="wave", smile=1.0)),
                 (ctx.at(68, "Eu"), dict(armR=(10, 12), handR="open"))])
    two(c, ctx, cam, mtr, atr, mx=1220, ax=700, andrei=A_TRV)
    label_pill(c, "Doamna Marie", 1220, 190, 52, appear=ctx.ap(68, "Marie") * (1 - ctx.ap(68, "Belgia", 0.4)), bg="#ffe7c4")
    k = ctx.ap(68, "cunoscută", 0.5)
    if card(c, 960, 210, 620, 170, appear=k):
        for i, kind in enumerate(("dark", "milk", "white")):
            chocolate_bar(c, -200 + i * 200, -20, 150, 60, kind=kind, wrapper=False)
        draw_text(c, "faimoasă pentru ciocolată", 0, 60, 40, "#5a3320", weight=800)
        c.restore()


def sh_s11_praline(c, ctx, t):
    choco_bg(c, ctx.T)
    soft_light(c, 960, 520, 700, "#ffe8c0", 60)
    praline_box(c, 640, 600, 1.15, appear=ctx.ap(68, "Chiar", 0.6))
    k = ctx.ap(68, "pralinele", 0.6)
    if k > 0:
        s = ease_out_back(min(1, k))
        praline(c, 1380, 560, 2.6 * s, kind=1, cut=True)
        label_pill(c, "umplutură", 1380, 820, 46, appear=ctx.ap(68, "umplutură"), pointer=(1380, 600))
    label_pill(c, "Bruxelles", 640, 220, 52, appear=ctx.ap(68, "Bruxelles", occ=0) if True else 0, bg="#fff3c4")
    label_pill(c, "pralinele", 1380, 260, 60, appear=k, bg="#ffe7c4")
    label_pill(c, "bomboane de ciocolată cu umplutură", W / 2, 990, 48, appear=ctx.ap(68, "bomboanele"))


def sh_s11_wash(c, ctx, t):
    cam = {"x": 0, "zoom": 1.0}
    hygiene_room(c, t=ctx.T, cam=cam)
    wash = ctx.at(70, "spălăm")
    coat_t = ctx.at(70, "halatul")
    water = ramp(ctx.T, wash - 0.2, 0.3) * (1 - ramp(ctx.T, coat_t - 0.3, 0.3))
    layer(c, cam, 1.0)
    sink(c, 470, G, 1.0, water=water, t=ctx.T, soap=water)
    atr = Track([(ctx.at(69), dict(armR=(60, 100), handR="open", brows=0.9, smile=0.8, look=(0.7, -0.2))),
                 (wash - 0.2, dict(armR=(70, 120), armL=(70, 120), handR="open", handL="open", turn=-0.2, look=(-0.4, 0.4))),
                 (coat_t - 0.3, dict(armR=(10, 12), armL=(10, 12), turn=0.45, look=(0.6, 0), smile=1.0))])
    fig = A_FAC if ctx.T >= coat_t + 0.2 else A_TRV
    pa = act(ctx, "Andrei", base=A_BASE, track=atr, listen_to="Marie")
    fig.draw(c, 760, G, 1.08, pa)
    mtr = Track([(ctx.at(70), dict(armR=(70, 30), handR="point", look=(-0.6, 0.3))),
                 (coat_t, dict(armR=(110, 40), handR="open", look=(-0.6, -0.2))),
                 (ctx.at(70, "boneta"), dict(armR=(150, 120), handR="open", look=(-0.5, -0.3)))])
    pm = act(ctx, "Marie", base=M_BASE, track=mtr, listen_to="Andrei")
    MARIE.draw(c, 1130, G, 1.0, pm)
    c.restore()
    sk = 1 - abs(ctx.T - coat_t - 0.2) / 0.5
    if sk > 0:
        for j in range(6):
            a = j * math.pi / 3 + ctx.T * 3
            sparkle(c, 760 + math.cos(a) * 160, 640 + math.sin(a) * 260, 26, sk)
    label_pill(c, "Pot să intru?", 760, 220, 50, appear=ctx.ap(69, "Pot") * (1 - ctx.ap(70, None, 0.4)))
    k0 = ctx.ap(70, "spălăm", 0.5)
    if card(c, 1600, 520, 420, 700, appear=max(k0, 0)):
        items = ((ctx.ap(70, "spălăm", 0.4), "spălăm mâinile", "hands"), (ctx.ap(70, "halatul", 0.4), "halat", "coat"),
                 (ctx.ap(70, "boneta", 0.4), "bonetă", "cap"))
        for i, (k, txt, ic) in enumerate(items):
            y = -220 + i * 220
            if k > 0:
                c.saveLayerAlpha(None, int(255 * min(1, k * 2)))
                if ic == "hands":
                    hands_icon(c, -110, y + 10, 1.0, ctx.T)
                elif ic == "coat":
                    coat_icon(c, -110, y, 1.0)
                else:
                    cap_icon(c, -110, y + 10, 1.0)
                draw_text(c, txt, 0, y + 16, 40, "#5a3320", weight=800, align="left")
                check_mark(c, 150, y + 70, 22, k=k)
                c.restore()
        c.restore()
    scene_title(c, t, "11. Intrarea în fabrică", t0=0.3, dur=2.6)


def sh_s11_rules(c, ctx, t):
    cam = cam_lerp({"x": 0, "zoom": 1.0}, {"x": 40, "zoom": 1.05}, ramp(t, 0, 14))
    hall(c, ctx, cam)
    layer(c, cam, 0.95)
    roaster(c, 400, 640, 1.1, ctx.T)
    melanger(c, 1600, 640, 0.95, ctx.T)
    c.restore()
    mtr = Track([(ctx.at(70, "Într") - 0.2, dict(armR=(110, 30), armL=(110, 30), handR="open", handL="open")),
                 (ctx.at(70, "nu"), dict(armR=(80, 60), handR="open", armL=(8, 10), brows=0.4, smile=0.4)),
                 (ctx.at(70, "periculoase"), dict(armR=(60, 100), handR="point", brows=-0.2, smile=0.3))])
    atr = Track([(ctx.at(70, "nu") + 0.3, dict(armR=(30, 140), armL=(30, 140), handR="fist", handL="fist", brows=0.8,
                                               smile=0.5))])
    two(c, ctx, cam, mtr, atr, mx=1140, ax=800)
    conveyor(c, -50, 1010, 2100, ctx.T, items="bars")
    kc = ctx.ap(70, "curat", 0.5)
    for j in range(8):
        sparkle(c, 200 + j * 220, 300 + (j % 3) * 120, 22 + (j % 2) * 10, kc * (0.6 + 0.4 * math.sin(ctx.T * 4 + j)))
    label_pill(c, "totul foarte curat", W / 2, 180, 54, appear=kc * (1 - ctx.ap(70, "nu", 0.4)), bg="#e3f0ff",
               border="#4a7ab0")
    k = ctx.ap(70, "atingem", 0.5)
    if k > 0:
        no_touch_icon(c, 1560, 250, 1.1 * ease_out_back(min(1, k)), k=k)
        label_pill(c, "nu atingem utilajele!", 1460, 400, 46, appear=k, bg="#fde3e0", border="#c0392b")
    kw = ctx.ap(70, "repede", 0.5)
    if kw > 0:
        warning(c, 400, 250, 1.1 * ease_out_back(min(1, kw)))
        label_pill(c, "se mișcă repede", 400, 400, 44, appear=kw, bg="#fff3c4")


# =====================================================================================================
# SCENE 12 – cleaning, sorting, roasting
# =====================================================================================================
def sh_s12_clean(c, ctx, t):
    cam = {"x": 0, "zoom": 1.0}
    hall(c, ctx, cam)
    layer(c, cam, 1.0)
    arr = eramp(ctx.T, ctx.at(71, "sosit") - 0.6, 1.0)
    for i in range(3):
        jute_sack(c, 140 + i * 130 - (1 - arr) * 500, 1000, 0.55, label="cacao" if i == 1 else None)
    run = ramp(ctx.T, ctx.at(71, "curățăm") - 0.3, 0.4)
    sieve_machine(c, 1020, 1000, 1.05, ctx.T, run=run, debris=run)
    c.restore()
    label_pill(c, "au sosit boabele!", 300, 620, 46, appear=ctx.ap(71, "sosit"))
    for key, txt, x, y in (("praf", "praf", 1560, 520), ("pietricele", "pietricele", 1600, 640),
                           ("frunze", "bucățele de frunze", 1620, 760)):
        label_pill(c, txt, x, y, 44, appear=ctx.ap(71, key), pointer=(1180, 880))
    label_pill(c, "curățarea", 1020, 200, 56, appear=ctx.ap(71, "curățăm"), bg="#ffe7c4")
    bar(c, ctx, 4, ctx.at(71, "curățăm") - 0.5)
    scene_title(c, t, "12. Pregătirea boabelor", t0=0.3, dur=2.6)


def sh_s12_sort(c, ctx, t):
    cam = {"x": 0, "zoom": 1.0}
    hall(c, ctx, cam)
    layer(c, cam, 1.0)
    sort_belt(c, 120, 760, 1680, ctx.T, speed=70, removed=1.0)
    c.restore()
    # close-up loupe on good vs bad
    k = ctx.ap(71, "sortăm", 0.6, delay=0.5)

    def inside(c_, r):
        c_.drawRect(skia.Rect(-r, -r, r, r), fill("#f4ead6"))
        for i in range(3):
            cocoa_bean(c_, -70 + i * 70, -30, 24, stage="dried", angle=20 * i)
        check_mark(c_, 0, 60, 30)
    magnifier(c, 560, 380, 170, inside, k=k)

    def inside2(c_, r):
        c_.drawRect(skia.Rect(-r, -r, r, r), fill("#f4ead6"))
        for i in range(2):
            c_.save(); c_.translate(-40 + i * 80, -30); c_.rotate(30 * i)
            c_.drawOval(skia.Rect(-26, -12, 26, 12), fill("#3a2a22"))
            c_.drawLine(-12, -12, 8, 12, stroke("#1a1010", 3))
            c_.restore()
        cross_out(c_, 0, 60, 26)
    magnifier(c, 1360, 380, 170, inside2, k=k)
    label_pill(c, "le sortăm", W / 2, 180, 56, appear=ctx.ap(71, "sortăm"), bg="#ffe7c4")
    label_pill(c, "boabe bune", 560, 620, 46, appear=k, bg="#e4f4e0", border="#3a9a4a")
    label_pill(c, "boabe stricate", 1360, 620, 46, appear=k, bg="#fde3e0", border="#c0392b")
    bar(c, ctx, 4, -10)


def sh_s12_roast(c, ctx, t):
    cam = cam_lerp({"x": 0, "zoom": 1.0}, {"x": -20, "zoom": 1.06}, ramp(t, 0, 10))
    hall(c, ctx, cam)
    layer(c, cam, 1.0)
    roaster(c, 700, 640, 1.65, ctx.T, glow=0.6 + 0.4 * ctx.ap(71, "prăjim", 0.8))
    k72 = ctx.ap(72, None, 0.6)
    aroma(c, 700, 420, ctx.T, k=max(ctx.ap(71, "prăjim", 0.8) * 0.6, k72), n=4)
    aroma(c, 1100, 520, ctx.T * 1.1, k=k72, n=3)
    atr = Track([(ctx.at(72) - 0.3, dict(armR=(40, 140), handR="open", look=(-0.6, -0.4), brows=1.0, smile=1.0,
                                         turn=-0.3)),
                 (ctx.at(72, "Acum"), dict(armR=(120, 40), armL=(120, 40), handR="open", handL="open", smile=1.0))])
    pa = act(ctx, "Andrei", base=dict(turn=-0.35, look=(-0.6, -0.2), smile=0.6), track=atr, listen_to="Marie",
             blink=0.8 if ctx.at(72) < ctx.T < ctx.at(72, "Acum") else 0)
    A_FAC.draw(c, 1440, G, 1.08, pa)
    c.restore()
    label_pill(c, "cuptoare mari, care se învârt", 700, 210, 50, appear=ctx.ap(71, "cuptoare"), pointer=(700, 380),
               bg="#ffe7c4")
    label_pill(c, "prăjirea", 1200, 300, 56, appear=ctx.ap(71, "prăjim") * (1 - ctx.ap(72, None, 0.4)), bg="#fff3c4")
    label_pill(c, "miroase a ciocolată!", 1440, 330, 48, appear=ctx.ap(72, "miroase") * 1.0, bg="#fff3c4") \
        if ctx.ap(72, "miroase") > 0 else None
    bar(c, ctx, stage_of(ctx, [(-1, 4), (ctx.at(71, "prăjim"), 5)]), -10)


def sh_s12_aroma(c, ctx, t):
    cam = {"x": 0, "zoom": 1.0}
    hall(c, ctx, cam)
    layer(c, cam, 0.95)
    roaster(c, 330, 640, 0.9, ctx.T)
    c.restore()
    mtr = Track([(ctx.at(73), dict(armR=(110, 40), handR="open", smile=0.9)),
                 (ctx.at(73, "Fiecare"), dict(armR=(80, 50), handR="point", look=(0.5, -0.3), turn=0.3)),
                 (ctx.at(73, "Așa"), dict(armR=(120, 30), armL=(120, 30), handR="open", handL="open", turn=-0.3))])
    two(c, ctx, cam, mtr, None, mx=900, ax=600, ms=0.95, asc=1.0)
    k = ctx.ap(73, "aroma", 0.5)
    aroma(c, 330, 420, ctx.T, k=k, n=4)
    label_pill(c, "aroma", 330, 230, 52, appear=k, bg="#fff3c4")
    kt = ctx.ap(73, "temperatura", 0.5)
    if card(c, 1450, 330, 600, 300, appear=kt):
        icon_thermo(c, -150, -10, 90, level=0.4 + 0.4 * ctx.ap(73, "temperatura", 1.5))
        draw_text(c, "temperatura", -150, 120, 36, "#5a3320", weight=800)
        if ctx.ap(73, "timpul") > 0:
            clock_icon(c, 130, -20, 80, ctx.T - ctx.at(73, "timpul"), fast=2)
            draw_text(c, "timpul", 130, 120, 36, "#5a3320", weight=800)
        c.restore()
    kg = ctx.ap(73, "gustul", 0.6)
    if kg > 0:
        for i, (shade, txt) in enumerate((("dark", "A"), ("milk", "B"), ("dark", "C"))):
            x = 1240 + i * 210
            pop_ = ease_out_back(min(1, ctx.ap(73, "gustul", 0.5, delay=i * 0.2)))
            if pop_ > 0:
                c.save(); c.translate(x, 760); c.scale(pop_, pop_)
                cel(c, poly([(-80, 60), (-80, -30), (-30, -60), (-30, -20), (20, -60), (20, -20), (80, -50), (80, 60)]),
                    ["#d8c8b0", "#c8b8d0", "#b8d0c8"][i], lw=3, rim=False)
                c.drawRect(skia.Rect(40, -110, 64, -40), fill("#9aa6b0"))
                chocolate_bar(c, 0, 120, 150, 54, kind=shade, wrapper=False)
                c.restore()
        label_pill(c, "fiecare fabrică – gustul ei", 1450, 980, 46, appear=kg, bg="#ffe7c4")
    bar(c, ctx, 5, -10)


# =====================================================================================================
# SCENE 13 – shelling, grinding, cocoa mass, pressing
# =====================================================================================================
def sh_s13_crack(c, ctx, t):
    cam = {"x": 0, "zoom": 1.0}
    hall(c, ctx, cam)
    c.drawRect(skia.Rect(0, 0, W, H), fill("#f4ead6", 170))
    k = eramp(ctx.T, ctx.at(74, "spargem") - 0.1, ctx.at(74, "coaja") - ctx.at(74, "spargem") + 0.9)
    bean_crack(c, W / 2, 540, 1.6, k)
    label_pill(c, "spargem boabele", W / 2, 180, 54, appear=ctx.ap(74, "spargem"), bg="#ffe7c4")
    label_pill(c, "coaja subțire", 380, 380, 48, appear=ctx.ap(74, "coaja"), pointer=(480, 560))
    label_pill(c, "miez de cacao", W / 2, 880, 56, appear=ctx.ap(74, "miez"), pointer=(W / 2, 640), bg="#fff3c4")
    bar(c, ctx, 6, ctx.at(74) - 0.2)
    scene_title(c, t, "13. Măcinarea", t0=0.3, dur=2.6)


def sh_s13_grind(c, ctx, t):
    cam = cam_lerp({"x": 0, "zoom": 1.0}, {"x": 30, "zoom": 1.06}, ramp(t, 0, 12))
    hall(c, ctx, cam)
    layer(c, cam, 1.0)
    flow = ramp(ctx.T, ctx.at(74, "devine") - 0.4, 0.8)
    grinder(c, 760, 1030, 1.0, ctx.T, run=1.0, flow=flow)
    c.restore()
    label_pill(c, "le măcinăm foarte fin", 760, 160, 52, appear=ctx.ap(74, "măcinăm"), bg="#ffe7c4")
    kh = ctx.ap(74, "încălzește", 0.5)
    if kh > 0:
        icon_thermo(c, 1380, 420, 90, level=0.3 + 0.5 * kh)
        label_pill(c, "se încălzește", 1560, 330, 44, appear=kh)
    label_pill(c, "se topește", 1560, 460, 44, appear=ctx.ap(74, "topește"))
    km = ctx.ap(74, "masa", 0.6)
    if km > 0:
        cocoa_mass_bowl(c, 1500, 760, 1.4 * ease_out_back(min(1, km)), ctx.T)
        label_pill(c, "masă de cacao", 1500, 920, 56, appear=km, bg="#fff3c4")
    label_pill(c, "pastă groasă și maronie", 1080, 640, 42, appear=ctx.ap(74, "pastă") * (1 - km), pointer=(1080, 830))
    bar(c, ctx, 6, -10)


def spoon(c, x, y, s=1.0, full=True, ang=-30):
    c.save(); c.translate(x, y); c.rotate(ang); c.scale(s, s)
    c.drawPath(capsule(0, 0, 0, -90, 6), fill("#c9d1d8")); c.drawPath(capsule(0, 0, 0, -90, 6), stroke(LINE, 2))
    bowl = ellipse(0, -110, 18, 26)
    cel(c, bowl, "#c9d1d8", lw=2.2, rim=False)
    if full:
        c.drawOval(skia.Rect(-13, -124, 13, -100), fill("#6b3a1e"))
    c.restore()


def sh_s13_taste(c, ctx, t):
    cam = {"x": 0, "zoom": 1.12, "y": -40}
    hall(c, ctx, cam)
    layer(c, cam, 0.95)
    grinder(c, 260, 1030, 0.8, ctx.T, flow=1.0)
    c.restore()
    taste = ctx.at(76, "Poți") + 0.5
    atr = Track([(ctx.at(75), dict(armR=(60, 110), handR="open", brows=0.9, smile=0.9, look=(0.6, -0.2))),
                 (taste, dict(armR=(70, 150), handR="hold", look=(0.2, 0.3))),
                 (ctx.at(77) - 0.2, dict(armR=(20, 30), handR="open", armL=(20, 30), expr="bitter", brows=-0.4,
                                         smile=-0.6)),
                 (ctx.at(77, "Bine"), dict(armR=(40, 120), handR="open", expr=None, brows=0.4, smile=0.8))])
    mtr = Track([(ctx.at(76), dict(armR=(70, 120), handR="hold", smile=0.8)),
                 (ctx.at(76, "amară") - 0.1, dict(armR=(60, 100), handR="point", brows=0.6, expr="wink")),
                 (ctx.at(76, "Nu"), dict(armR=(40, 60), handR="open", expr=None)),
                 (ctx.at(77), dict(armR=(8, 10), expr="laugh", smile=1.0)),
                 (ctx.at(77, "Bine"), dict(expr=None, smile=0.9))])
    pm, pa = two(c, ctx, cam, mtr, atr, mx=1240, ax=760)
    if ctx.T > ctx.at(76) - 0.2 and ctx.T < ctx.at(77) - 0.2:
        if ctx.T < taste:
            hx, hy = MARIE.hand_pos(*to_screen(cam, 1.0, 1240, G), 1.0 * cam["zoom"], pm, "R")
        else:
            hx, hy = A_FAC.hand_pos(*to_screen(cam, 1.0, 760, G), 1.08 * cam["zoom"], pa, "R")
        spoon(c, hx, hy, 1.0 * cam["zoom"], full=ctx.T < taste + 0.6)
    label_pill(c, "Pot să gust?", 760, 200, 50, appear=ctx.ap(75, "Pot") * (1 - ctx.ap(76, None, 0.4)))
    label_pill(c, "amară!", 1500, 230, 58, appear=ctx.ap(76, "amară") * (1 - ctx.ap(77, "Bine", 0.4)),
               bg="#fde3e0", border="#c0392b")
    kz = ctx.ap(76, "zahăr", 0.5)
    if card(c, 1560, 470, 300, 220, appear=kz * (1 - ctx.ap(77, "Bine", 0.4))):
        sugar_cube(c, 0, -10, 90, rot=10)
        cross_out(c, 0, -10, 70, k=kz)
        draw_text(c, "fără zahăr", 0, 90, 34, "#5a3320", weight=800)
        c.restore()
    if ctx.ap(77, "Iar") > 0:
        k = ctx.ap(77, "Iar") * (1 - ctx.ap(77, "Bine", 0.5))
        thought_bubble(c, 520, 230, 260, 190, appear=k, tail=(640, 400))
        if k > 0.5:
            cocoa_bean(c, 480, 230, 40, stage="pulp")
            cocoa_bean(c, 560, 220, 36, stage="dried", angle=40)
    label_pill(c, "Bine că nu e gata!", 760, 200, 50, appear=ctx.ap(77, "Bine"), bg="#fff3c4")
    bar(c, ctx, 6, -10)


def sh_s13_press(c, ctx, t):
    cam = {"x": 0, "zoom": 1.0}
    hall(c, ctx, cam)
    layer(c, cam, 1.0)
    k = eramp(ctx.T, ctx.at(78, "presarea") - 0.1, 2.4)
    press(c, 470, 1040, 0.95, ctx.T, k)
    c.restore()
    label_pill(c, "presa", 470, 170, 54, appear=ctx.ap(78, "presarea"), bg="#ffe7c4")
    label_pill(c, "2 lucruri", 960, 170, 50, appear=ctx.ap(78, "două"), bg="#fff3c4")
    ku = ctx.ap(78, "untul", 0.5)
    if ku > 0:
        arrow(c, 760, 600, 980, 420, color="#c8873f", w=10, progress=ku)
        butter_block(c, 1140, 400, 1.4 * ease_out_back(min(1, ku)))
        label_pill(c, "unt de cacao", 1140, 260, 50, appear=ku, bg="#fff3c4")
        label_pill(c, "o grăsime gălbuie", 1140, 540, 40, appear=ctx.ap(78, "grăsime"))
    kp = ctx.ap(78, "pudra", 0.5)
    if kp > 0:
        arrow(c, 760, 860, 980, 900, color="#c8873f", w=10, progress=kp)
        powder_pile(c, 1140, 960, 1.3, kp)
        label_pill(c, "pudră de cacao", 1140, 760, 50, appear=kp, bg="#fff3c4")
    kc = ctx.ap(78, "prăjituri", 0.5)
    if kc > 0:
        cake(c, 1560, 960, 1.1 * ease_out_back(min(1, kc)))
        label_pill(c, "prăjituri", 1560, 690, 44, appear=kc)
    km = ctx.ap(78, "cacaua", 0.5)
    if km > 0:
        mug(c, 1730, 960, 0.9 * ease_out_back(min(1, km)), ctx.T)
        label_pill(c, "cacao caldă", 1700, 760, 42, appear=km)
    bar(c, ctx, 6, -10)


# =====================================================================================================
# SCENE 14 – ingredients
# =====================================================================================================
def sh_s14_recipe(c, ctx, t):
    cam = {"x": 0, "zoom": 1.0}
    hall(c, ctx, cam)
    c.drawRect(skia.Rect(0, 0, W, H), fill("#f4ead6", 150))
    if card(c, W / 2, 560, 1600, 760, appear=ramp(ctx.T, ctx.at(79) + 0.1, 0.5)):
        draw_text(c, "Rețeta", 0, -290, 70, "#6b2a14", weight=800)
        items = [("masă", "masă de cacao", lambda x, y: cocoa_mass_bowl(c, x, y, 1.1, ctx.T)),
                 ("unt", "unt de cacao", lambda x, y: butter_block(c, x, y, 1.1)),
                 ("zahăr", "zahăr", lambda x, y: sugar_bowl(c, x, y, 1.1))]
        for i, (key, txt, fn) in enumerate(items):
            k = ctx.ap(79, key, 0.5)
            x = -560 + i * 400
            if k > 0:
                c.save(); c.translate(x, -40); s = ease_out_back(min(1, k)); c.scale(s, s)
                fn(0, 0)
                c.restore()
                draw_text(c, txt, x, 140, 40, "#5a3320", weight=800)
            if i > 0 and k > 0:
                draw_text(c, "+", x - 200, -10, 90, "#c0532a", weight=800)
        kl = ctx.ap(79, "lapte", 0.5)
        if kl > 0:
            draw_text(c, "+", 440, -10, 90, "#c0532a", weight=800)
            c.save(); c.translate(620, -40); s = ease_out_back(min(1, kl)); c.scale(s, s)
            milk_powder(c, 0, 0, 1.0)
            c.restore()
            draw_text(c, "lapte praf", 620, 140, 40, "#5a3320", weight=800)
            label_pill(c, "pentru ciocolata cu lapte", 620, 260, 38, appear=kl, bg="#e3f0ff", border="#4a7ab0")
        c.restore()
    bar(c, ctx, 7, ctx.at(79) - 0.2)
    scene_title(c, t, "14. Ingredientele", t0=0.3, dur=2.6)


def sh_s14_wrapper(c, ctx, t):
    cam = {"x": 0, "zoom": 1.08, "y": -30}
    hall(c, ctx, cam)
    atr = Track([(ctx.at(80) - 0.3, dict(armR=(80, 120), handR="hold", armL=(60, 130), handL="hold", smile=1.0, brows=1.0,
                                         look=(0.7, -0.2)))])
    pm, pa = two(c, ctx, cam, None, atr, mx=1560, ax=520)
    hx, hy = A_FAC.hand_pos(*to_screen(cam, 1.0, 560, G), 1.08 * cam["zoom"], pa, "R")
    chocolate_bar(c, hx + 30, hy - 10, 200, 90, kind="milk", wrapper=True)
    k = ctx.ap(80, "ambalajul", 0.5)
    if card(c, 1020, 400, 640, 480, appear=max(ctx.ap(80, None, 0.5), 0), bg="#f3e3c2", border="#8a3a22"):
        draw_text(c, "Ingrediente:", -260, -150, 52, "#6b2a14", weight=800, align="left")
        for i, txt in enumerate(("zahăr", "masă de cacao", "unt de cacao", "lapte praf")):
            y = -70 + i * 70
            draw_text(c, txt, -220, y + 16, 44, "#4a2010", name="Nunito", weight=800, align="left")
            check_mark(c, 220, y, 24, k=ctx.ap(80, "Exact", 0.4, delay=0.25 * i) if True else 0)
        c.restore()


def sh_s14_sources(c, ctx, t):
    paper_bg(c, "#f6ead2", "#ead6b2")
    k1 = ctx.ap(81, "trestie", 0.6)
    if k1 > 0:
        sugar_cane(c, 260, 900, 0.95 * ease_out_back(min(1, k1)), ctx.T)
        label_pill(c, "trestie de zahăr", 260, 970, 40, appear=k1)
    k2 = ctx.ap(81, "sfeclă", 0.6)
    if k2 > 0:
        sugar_beet(c, 720, 640, 1.3 * ease_out_back(min(1, k2)))
        label_pill(c, "sfeclă de zahăr", 720, 970, 40, appear=k2)
    kr = ctx.ap(81, "România", 0.6)
    if kr > 0:
        draw_flag(c, "RO", 860, 250, 180, t=ctx.T, pole_h=300)
        label_pill(c, "crește și în România", 720, 160, 42, appear=kr, bg="#fff3c4")
    kv = ctx.ap(81, "vaci", 0.6)
    if kv > 0:
        cow(c, 1220, 900, 0.9 * ease_out_back(min(1, kv)), ctx.T)
        label_pill(c, "laptele vine de la vaci", 1250, 970, 40, appear=kv)
    ks = ctx.ap(81, "Cât", 0.6)
    lv = (0.55 + 0.25 * math.sin(ctx.T * 1.3), 0.4 + 0.25 * math.sin(ctx.T * 1.7 + 1), 0.5 + 0.3 * math.sin(ctx.T * 1.1 + 2))
    mix_sliders(c, 1560, 450, lv, ("cacao", "zahăr", "lapte"), ("#6b3a1e", "#ffffff", "#9fd0f0"), appear=ks)
    label_pill(c, "cât punem din fiecare → alt gust", 1480, 180, 40, appear=ctx.ap(81, "gustul"), bg="#ffe7c4")
    label_pill(c, "Zahărul", 480, 120, 54, appear=ctx.ap(81, "Zahărul") * (1 - kr), bg="#ffe7c4")
    bar(c, ctx, 7, -10)


# =====================================================================================================
# SCENE 15 – types of chocolate
# =====================================================================================================
def sh_s15_guess(c, ctx, t):
    cam = {"x": 0, "zoom": 1.12, "y": -40}
    hall(c, ctx, cam)
    mtr = Track([(ctx.at(82), dict(armR=(90, 120), handR="open", brows=0.9, smile=1.0, expr="wink")),
                 (ctx.at(82, "câte"), dict(expr=None)),
                 (ctx.at(84), dict(armR=(150, 40), handR="open", armL=(150, 40), handL="open", smile=1.0, brows=1.0))])
    atr = Track([(ctx.at(83), dict(armR=(60, 140), handR="open", expr="think", look=(0.3, -0.6))),
                 (ctx.at(83, "trei"), dict(armR=(110, 60), handR="open", expr=None, brows=0.6, smile=0.7))])
    two(c, ctx, cam, mtr, atr, mx=1240, ax=720)
    label_pill(c, "Câte feluri?", 1240, 200, 54, appear=ctx.ap(82, "Ghici") * (1 - ctx.ap(83, "trei", 0.3)), bg="#fff3c4")
    k = ctx.ap(83, "trei", 0.5)
    if k > 0:
        draw_text(c, "3?", 720, 300, 150 * ease_out_back(min(1, k)), "#c0532a", weight=800, outline="#fff8ea", ow=14)
    label_pill(c, "Bravo!", 1240, 200, 64, appear=ctx.ap(84, "Bravo"), bg="#e4f4e0", border="#3a9a4a")
    scene_title(c, t, "15. Tipuri de ciocolată", t0=0.3, dur=2.6)


def sh_s15_types(c, ctx, t):
    paper_bg(c, "#f6ead2", "#ead6b2")
    xs = (380, 960, 1540)
    kinds = (("dark", "neagră", "neagră"), ("milk", "lapte", "cu lapte"), ("white", "albă", "albă"))
    for i, (kind, key, name) in enumerate(kinds):
        k = ctx.ap(84, key, 0.5)
        if k <= 0:
            continue
        s = ease_out_back(min(1, k))
        c.save(); c.translate(xs[i], 420); c.scale(s, s)
        chocolate_bar(c, 0, 0, 380, 190, kind=kind, wrapper=False, angle=-4)
        c.restore()
        label_pill(c, f"ciocolată {name}", xs[i], 200, 48, appear=k, bg="#ffe7c4")
    label_pill(c, "multă cacao", xs[0], 620, 42, appear=ctx.ap(84, "multă"))
    label_pill(c, "gust intens, puțin amărui", xs[0], 720, 40, appear=ctx.ap(84, "intens"))
    label_pill(c, "mai dulce", xs[1], 620, 42, appear=ctx.ap(84, "dulce"))
    label_pill(c, "mai delicat", xs[1], 720, 42, appear=ctx.ap(84, "delicat"))
    kq = ctx.ap(85, "cacao", 0.5) * (1 - ctx.ap(86, "unt", 0.4))
    if kq > 0:
        draw_text(c, "?", xs[2] + 170, 330, 130 * ease_out_back(min(1, kq)), "#c0532a", weight=800, outline="#fff8ea", ow=12)
    ku = ctx.ap(86, "unt", 0.5)
    if ku > 0:
        butter_block(c, xs[2] - 110, 690, 0.8)
        check_mark(c, xs[2] + 60, 680, 34, k=ku)
        draw_text(c, "unt de cacao", xs[2] + 60, 770, 34, "#3a7a3a", weight=800)
    km = ctx.ap(86, "masă", 0.5)
    if km > 0:
        cocoa_mass_bowl(c, xs[2] - 110, 900, 0.6)
        cross_out(c, xs[2] + 60, 880, 30, k=km)
        draw_text(c, "masă de cacao", xs[2] + 60, 970, 34, "#c0392b", weight=800)
    label_pill(c, "de aceea e albă, nu maro", xs[1], 960, 44, appear=ctx.ap(86, "albă"), bg="#fff3c4")


def sh_s15_percent(c, ctx, t):
    paper_bg(c, "#f6ead2", "#ead6b2")
    pk = ctx.ap(86, "ambalaj", 0.6)
    for i, (pct, kind) in enumerate(((30, "milk"), (50, "milk"), (70, "dark"))):
        k = ctx.ap(86, "ambalaj", 0.5, delay=0.2 * i)
        if k <= 0:
            continue
        s = ease_out_back(min(1, k))
        c.save(); c.translate(430 + i * 530, 470 - i * 30); c.scale(s, s)
        percent_bar(c, 0, 0, 400, 190, pct, kind=kind)
        c.restore()
    label_pill(c, "pe ambalaj: câtă cacao are", W / 2, 170, 52, appear=pk, bg="#ffe7c4")
    ka = ctx.ap(86, "mare", 0.8)
    arrow(c, 300, 760, 1640, 700, color="#c0532a", w=16, progress=ka, bend=-0.05)
    label_pill(c, "număr mai mare", 960, 860, 46, appear=ka)
    label_pill(c, "gust mai intens", 1560, 860, 50, appear=ctx.ap(86, "intens", occ=0), bg="#fff3c4")


# =====================================================================================================
# SCENE 16 – mixing, refining, conching
# =====================================================================================================
def sh_s16_refine(c, ctx, t):
    cam = cam_lerp({"x": 0, "zoom": 1.0}, {"x": 20, "zoom": 1.05}, ramp(t, 0, 12))
    hall(c, ctx, cam)
    layer(c, cam, 1.0)
    melanger(c, 330, 700, 0.75, ctx.T)
    roller_refiner(c, 1060, 1030, 1.0, ctx.T, run=ramp(ctx.T, ctx.at(87, "rafinăm") - 0.4, 0.5))
    c.restore()
    label_pill(c, "amestecăm", 330, 300, 48, appear=ctx.ap(87, "amestecăm"))
    label_pill(c, "rafinăm", 1060, 170, 56, appear=ctx.ap(87, "rafinăm"), bg="#ffe7c4")
    label_pill(c, "cilindri", 760, 460, 46, appear=ctx.ap(87, "cilindri"), pointer=(900, 640))
    kf = ctx.ap(87, "fine", 0.8)

    def coarse(c_, r):
        c_.drawRect(skia.Rect(-r, -r, r, r), fill("#9a5a30"))
        rr = random.Random(2)
        f = kf
        n = int(14 + 120 * f)
        for i in range(n):
            sz = lerp(22, 4, f)
            x, y = rr.uniform(-r, r), rr.uniform(-r, r)
            c_.drawCircle(x, y, sz * rr.uniform(0.6, 1.1), fill("#6b3a1e"))
            c_.drawCircle(x - sz * 0.2, y - sz * 0.2, sz * 0.3, fill("#c08050", 160))
    magnifier(c, 1560, 470, 190, coarse, k=ctx.ap(87, "macină", 0.6))
    label_pill(c, "foarte fin", 1560, 740, 46, appear=kf, bg="#fff3c4")
    label_pill(c, "nu le mai simți pe limbă", 1560, 840, 40, appear=ctx.ap(87, "limbă"))
    bar(c, ctx, stage_of(ctx, [(-1, 7), (ctx.at(87, "rafinăm"), 8)]), ctx.at(87) - 0.2)
    scene_title(c, t, "16. Prepararea", t0=0.3, dur=2.6)


def sh_s16_conche(c, ctx, t):
    cam = {"x": 0, "zoom": 1.0}
    hall(c, ctx, cam)
    layer(c, cam, 1.0)
    melanger(c, 520, 700, 1.25, ctx.T * 0.6)
    atr = Track([(ctx.at(88), dict(armR=(60, 110), handR="open", brows=0.8, smile=0.8, look=(-0.5, -0.2))),
                 (ctx.at(90), dict(armR=(130, 60), armL=(130, 60), handR="open", handL="open", brows=1.0, smile=0.6,
                                   expr="wonder")),
                 (ctx.at(90, "Bine"), dict(armR=(40, 120), handR="open", armL=(8, 10), expr="laugh", smile=1.0))])
    pa = act(ctx, "Andrei", base=dict(turn=-0.4, look=(-0.6, 0), smile=0.7), track=atr, listen_to="Marie")
    A_FAC.draw(c, 1560, G, 1.05, pa)
    c.restore()
    label_pill(c, "Și apoi?", 1560, 220, 48, appear=ctx.ap(88, None) * (1 - ctx.ap(89, None, 0.4)))
    label_pill(c, "conșarea", 520, 180, 58, appear=ctx.ap(89, "conșarea"), bg="#ffe7c4")
    ko = ctx.ap(89, "ore", 0.5)
    if ko > 0:
        clock_icon(c, 1060, 330, 90 * ease_out_back(min(1, ko)), ctx.T - ctx.at(89, "ore"), fast=8)
        label_pill(c, "ore în șir", 1060, 470, 42, appear=ko)
    kz = ctx.ap(89, "zile", 0.5)
    if kz > 0:
        calendar(c, 1060, 640, 0.75, eramp(ctx.T, ctx.at(89, "zile"), 1.4) * 3, total=3, title="zile", appear=kz)
    ks = ctx.ap(89, "mătasea", 0.8)
    silk_ribbon(c, 860, 980, 560, ctx.T, k=ks)
    label_pill(c, "fină ca mătasea", 1140, 880, 44, appear=ks, bg="#fff3c4")
    aroma(c, 520, 420, ctx.T, k=ctx.ap(89, "aromă", 0.6), n=4)
    label_pill(c, "aromă bogată", 260, 420, 42, appear=ctx.ap(89, "aromă"))
    label_pill(c, "Bine că o face mașina!", 1560, 220, 46, appear=ctx.ap(90, "Bine"), bg="#fff3c4")
    bar(c, ctx, 9, ctx.at(89) - 0.2)


# =====================================================================================================
# SCENE 17 – tempering, molding, cooling, demolding
# =====================================================================================================
def sh_s17_temper(c, ctx, t):
    paper_bg(c, "#f6ead2", "#ead6b2")
    steps = [(ctx.at(91, "Încălzim"), 0.0), (ctx.at(91, "răcim"), 0.3), (ctx.at(91, "încălzim", occ=0), 0.62),
             (ctx.at(91, "exacte"), 0.85), (ctx.at(91, "exacte") + 0.8, 1.0)]
    k = 0.0
    for (t0, k0), (t1, k1) in zip(steps, steps[1:]):
        if ctx.T >= t0:
            k = lerp(k0, k1, clamp01((ctx.T - t0) / max(0.1, t1 - t0)))
    temper_graph(c, 160, 760, 820, 460, k if ctx.T > steps[0][0] - 0.2 else 0)
    label_pill(c, "temperarea", 570, 150, 58, appear=ctx.ap(91, "temperarea"), bg="#ffe7c4")
    label_pill(c, "temperaturi foarte exacte", 570, 900, 42, appear=ctx.ap(91, "exacte"))
    kl = ctx.ap(91, "lucioasă", 0.6)
    if kl > 0:
        s = ease_out_back(min(1, kl))
        c.save(); c.translate(1460, 420); c.scale(s, s)
        chocolate_bar(c, 0, 0, 480, 220, kind="milk", wrapper=False, angle=-6)
        c.restore()
        for j in range(4):
            sparkle(c, 1300 + j * 110, 360 + (j % 2) * 80, 26, kl * (0.5 + 0.5 * math.sin(ctx.T * 5 + j)))
        label_pill(c, "lucioasă", 1460, 200, 52, appear=kl, bg="#fff3c4")
    kc = ctx.ap(91, "crac", 0.4)
    if kc > 0:
        draw_text(c, "„crac”", 1460, 800, 120 * ease_out_back(min(1, kc)), "#c0532a", weight=800, outline="#fff8ea", ow=12)
    bar(c, ctx, 10, ctx.at(91) - 0.2)
    scene_title(c, t, "17. Obținerea tabletelor", t0=0.3, dur=2.6)


def sh_s17_crac(c, ctx, t):
    cam = {"x": 0, "zoom": 1.25, "y": -80}
    hall(c, ctx, cam)
    snap = ctx.at(92, "crac") - 0.15
    atr = Track([(ctx.at(92) - 0.3, dict(armR=(60, 130), handR="hold", armL=(60, 130), handL="hold", smile=1.0, brows=0.9,
                                         look=(0.0, 0.4), turn=0.1)),
                 (snap, dict(armR=(80, 110), armL=(80, 110), smile=1.0, brows=1.0)),
                 (snap + 0.3, dict(armR=(100, 100), armL=(100, 100), look=(0.0, -0.3)))])
    layer(c, cam, 1.0)
    pa = act(ctx, "Andrei", base=dict(turn=0.1, smile=0.8), track=atr)
    A_FAC.draw(c, 960, G, 1.1, pa)
    c.restore()
    hl = A_FAC.hand_pos(*to_screen(cam, 1.0, 960, G), 1.1 * cam["zoom"], pa, "L")
    hr = A_FAC.hand_pos(*to_screen(cam, 1.0, 960, G), 1.1 * cam["zoom"], pa, "R")
    mx, my = (hl[0] + hr[0]) / 2, (hl[1] + hr[1]) / 2
    if ctx.T < snap:
        chocolate_bar(c, mx, my - 20, 300, 130, kind="milk", wrapper=False)
    else:
        sp = ease(clamp01((ctx.T - snap) / 0.25))
        chocolate_bar(c, mx - 80 - 40 * sp, my - 20, 150, 130, kind="milk", wrapper=False, angle=-12 * sp)
        chocolate_bar(c, mx + 80 + 40 * sp, my - 20, 150, 130, kind="milk", wrapper=False, angle=12 * sp)
        kk = ctx.ap(92, "crac", 0.3)
        draw_text(c, "CRAC!", 1420, 560, 130 * ease_out_back(min(1, kk)), "#c0532a", weight=800, outline="#fff8ea", ow=14)
    label_pill(c, "Ca tableta mea!", 960, 170, 54, appear=ctx.ap(92, "tableta"), bg="#fff3c4")
    bar(c, ctx, 10, -10)


def sh_s17_pour(c, ctx, t):
    cam = {"x": 0, "zoom": 1.0}
    hall(c, ctx, cam)
    layer(c, cam, 1.0)
    conveyor(c, -50, 860, 2100, ctx.T, items=None)
    c.restore()
    t_pour = ctx.at(93, "turnată")
    fk = eramp(ctx.T, t_pour - 0.4, 2.2)
    shake = ctx.ap(93, "scuturate", 0.3) * (1 - ramp(ctx.T, ctx.at(93, "aer") + 0.8, 0.4))
    pour_nozzle(c, 640, 640, ctx.T, flow=ramp(ctx.T, t_pour - 0.6, 0.3) * (1 - ramp(ctx.T, t_pour + 2.0, 0.3)))
    mold_tray(c, 300, 820, 1300, fill_k=fk, t=ctx.T, shake=shake, nuts=ctx.ap(93, "nuci", 0.5),
              bubbles=ctx.ap(93, "bulele", 0.5) * (1 - ramp(ctx.T, ctx.at(93, "aer") + 1.2, 0.5)), n=4)
    label_pill(c, "turnată în forme", 640, 230, 52, appear=ctx.ap(93, "turnată"), bg="#ffe7c4")
    for i, (key, txt, x) in enumerate((("nuci", "nuci", 1180), ("alune", "alune", 1420), ("stafide", "stafide", 1660))):
        k = ctx.ap(93, key, 0.5)
        if k > 0:
            if key == "alune":
                hazelnut(c, x, 450, 1.1 * ease_out_back(min(1, k)))
            elif key == "nuci":
                cel(c, catmull([(x - 40, 450), (x - 10, 410), (x + 40, 430), (x + 30, 480), (x - 20, 490)]), "#c89a5a", lw=2.6)
                c.drawLine(x - 30, 450, x + 30, 452, stroke("#8a5a32", 3))
            else:
                for j in range(3):
                    c.drawOval(skia.Rect(x - 40 + j * 28, 440 + (j % 2) * 10, x - 16 + j * 28, 462 + (j % 2) * 10),
                               fill("#4a2030"))
            label_pill(c, txt, x, 560, 44, appear=k)
    label_pill(c, "le scuturăm ușor: ies bulele de aer", W / 2, 1000, 44, appear=ctx.ap(93, "bulele"), bg="#fff3c4")
    bar(c, ctx, 11, -10)


def sh_s17_cool(c, ctx, t):
    cam = {"x": 0, "zoom": 1.0}
    hall(c, ctx, cam)
    layer(c, cam, 1.0)
    conveyor(c, -50, 900, 2100, ctx.T, items=None)
    # trays travelling through the tunnel
    for i in range(4):
        xx = (i * 520 + ctx.T * 70) % 2400 - 400
        solid = clamp01((xx - 700) / 600)
        mold_tray(c, xx, 870, 380, fill_k=1.0, t=ctx.T, n=3, solid=solid)
    cooling_tunnel(c, 640, 900, 820, 420, ctx.T)
    c.restore()
    atr = Track([(ctx.at(94), dict(armR=(60, 120), handR="open", brows=0.8, look=(0.6, -0.3))),
                 (ctx.at(96), dict(armR=(130, 50), handR="open", armL=(130, 50), handL="open", smile=1.0, brows=1.0))])
    pm, pa = None, None
    layer(c, cam, 1.0)
    pa = act(ctx, "Andrei", base=A_BASE, track=atr, listen_to="Marie")
    A_FAC.draw(c, 330, G + 20, 0.9, pa)
    mtr = Track([(ctx.at(95), dict(armR=(80, 30), handR="point", look=(-0.6, -0.3))),
                 (ctx.at(97), dict(armR=(120, 40), handR="open", smile=1.0))])
    pm = act(ctx, "Marie", base=M_BASE, track=mtr, listen_to="Andrei")
    MARIE.draw(c, 1660, G + 20, 0.85, pm)
    c.restore()
    label_pill(c, "Și cum se face tare?", 330, 300, 44, appear=ctx.ap(94, None) * (1 - ctx.ap(95, None, 0.4)))
    label_pill(c, "tunelul rece", 1050, 170, 56, appear=ctx.ap(95, "tunel"), bg="#e3f0ff", border="#4a7ab0")
    label_pill(c, "se răcește", 880, 290, 42, appear=ctx.ap(95, "răcește"))
    label_pill(c, "se întărește", 1220, 290, 42, appear=ctx.ap(95, "întărește"))
    k = ctx.ap(96, "lichidă", 0.5)
    if card(c, 960, 1000 - 400, 620, 150, appear=k * (1 - ctx.ap(97, None, 0.4))):
        drop = catmull([(-200, -50), (-176, 0), (-184, 30), (-200, 38), (-216, 30), (-224, 0)], tension=0.4)
        cel(c, drop, "#6b3a1e", lw=2.4, rim=False)
        draw_text(c, "lichidă", -110, 14, 38, "#5a3320", weight=800, align="left")
        arrow(c, 60, 0, 110, 0, color="#c0532a", w=8)
        chocolate_bar(c, 170, 0, 70, 40, kind="milk", wrapper=False)
        draw_text(c, "solidă", 230, 14, 38, "#5a3320", weight=800, align="left")
        c.restore()
    bar(c, ctx, 12, -10)


def sh_s17_demold(c, ctx, t):
    cam = {"x": 0, "zoom": 1.0}
    hall(c, ctx, cam)
    layer(c, cam, 1.0)
    conveyor(c, -50, 1000, 2100, 0.0, items=None)
    c.restore()
    k = eramp(ctx.T, ctx.at(97, "întoarcem") - 0.2, 1.6)
    demold(c, 460, 720, 1000, k, n=4)
    label_pill(c, "Exact!", 1600, 200, 56, appear=ctx.ap(97, "Exact") * (1 - ctx.ap(97, "întoarcem", 0.4)),
               bg="#e4f4e0", border="#3a9a4a")
    label_pill(c, "întoarcem formele", 960, 220, 50, appear=ctx.ap(97, "întoarcem"), bg="#ffe7c4")
    label_pill(c, "tabletele sunt gata!", 960, 330, 50, appear=ctx.ap(97, "gata"), bg="#fff3c4")
    bar(c, ctx, 12, -10)


# =====================================================================================================
# SCENE 18 – packaging; goodbye
# =====================================================================================================
def sh_s18_pack(c, ctx, t):
    cam = {"x": 0, "zoom": 1.0}
    hall(c, ctx, cam)
    layer(c, cam, 1.0)
    conveyor(c, -50, 900, 2100, ctx.T, items="wrapped" if ctx.T > ctx.at(98, "învelite") else "bars", speed=90)
    c.restore()
    kw = ctx.ap(98, "învelite", 0.5)
    if kw > 0:
        s = ease_out_back(min(1, kw))
        c.save(); c.translate(560, 420); c.scale(s, s)
        wrapped_bar(c, 0, 0, 420, 170)
        c.restore()
        label_pill(c, "învelite", 560, 230, 50, appear=kw, bg="#ffe7c4")
    label_sticker(c, 1000, 420, 1.1, k=ctx.ap(98, "etichetă", 0.5))
    label_pill(c, "eticheta cu ingredientele", 1000, 600, 42, appear=ctx.ap(98, "etichetă"))
    kb = ctx.ap(98, "cutii", 0.5)
    if kb > 0:
        close = ramp(ctx.T, ctx.at(98, "cutii") + 0.6, 0.6)
        for i in range(2):
            carton(c, 1420 + i * 300, 880, 260, 200 * ease_out_back(min(1, kb)), open_=1 - close, label="CIOCOLATĂ")
        label_pill(c, "în cutii", 1570, 560, 46, appear=kb)
    k = ctx.ap(98, "magazine", 0.6)
    if k > 0:
        c.drawRect(skia.Rect(0, 0, W, H), fill("#f4ead6", int(255 * min(1, k * 1.5))))
        for i, aw in enumerate(("#c0532a", "#2f6fb8", "#3f8a4a", "#e0a030")):
            kk = ctx.ap(98, "magazine", 0.5, delay=0.2 * i)
            if kk > 0:
                shop(c, 300 + i * 440, 900, 0.85 * ease_out_back(min(1, kk)), awning=aw)
        truck(c, 300 + ramp(ctx.T, ctx.at(98, "magazine"), 3.0) * 1400, 1040, 0.8, ctx.T, cargo=8, moving=1.0, boxes=True)
        label_pill(c, "spre magazine din multe țări", W / 2, 200, 52, appear=ctx.ap(98, "magazine", delay=0.3), bg="#ffe7c4")
    bar(c, ctx, 13, ctx.at(98) - 0.2)
    scene_title(c, t, "18. Ambalarea", t0=0.3, dur=2.6)


def sh_s18_bye(c, ctx, t):
    cam = cam_lerp({"x": 0, "zoom": 1.1, "y": -40}, {"x": 0, "zoom": 1.16, "y": -50}, ramp(t, 0, 10))
    hall(c, ctx, cam)
    atr = Track([(ctx.at(99), dict(armR=(130, 50), handR="open", armL=(130, 50), handL="open", smile=1.0, brows=0.9)),
                 (ctx.at(99, "mulțumesc") - 0.1, dict(armR=(40, 140), handR="open", armL=(40, 140), handL="open",
                                                      smile=1.0, look=(0.6, 0))),
                 (ctx.at(100), dict(armR=(10, 12), armL=(10, 12)))])
    mtr = Track([(ctx.at(100), dict(armR=(110, 40), handR="open", smile=1.0, brows=0.6)),
                 (ctx.at(100, "Poftă") - 0.1, dict(armR=(70, 120), handR="point", smile=1.0)),
                 (ctx.at(100, "măsură") - 0.1, dict(armR=(80, 130), handR="point", expr="wink", smile=1.0)),
                 (ctx.at(100, "măsură") + 1.2, dict(armR=(150, 40), handR="wave", expr=None))])
    two(c, ctx, cam, mtr, atr, mx=1220, ax=720)
    kr = ctx.ap(99, "România", 0.5) * (1 - ctx.ap(100, None, 0.5))
    if card(c, 720, 200, 600, 160, appear=kr):
        draw_flag(c, "RO", -270, -40, 110, t=ctx.T, pole=False, shadow=False)
        draw_text(c, "chiar și în România!", -130, 16, 40, "#5a3320", weight=800, align="left")
        c.restore()
    label_pill(c, "Mulțumesc, doamna Marie!", 720, 380, 44, appear=ctx.ap(99, "mulțumesc") * (1 - ctx.ap(100, None, 0.5)),
               bg="#fff3c4")
    label_pill(c, "Poftă bună… dar cu măsură!", W / 2, 180, 58, appear=ctx.ap(100, "Poftă"), bg="#ffe7c4")


def sh_map_home(c, ctx, t):
    route_shot(c, t, ROUTE_BE_RO, (6, 49, 4.0), (16, 47, 3.4), 5.0, "Belgia", "România", "România", "#c0392b",
               hl=(("ROU", "#e0a030", ramp(t, 3.4, 0.5)),))


# =====================================================================================================
def build():
    from .director import Ctx
    c0 = Ctx(0)
    a = c0.at
    S = []
    mb1 = c0.hold_range("map_belgium")[1]
    h0, h1 = c0.hold_range("map_home")
    S.append(Shot(mb1, a(67, "Steagul") - 0.2, sh_s11_map, "s11 map"))
    S.append(Shot(a(67, "Steagul") - 0.2, a(68) + 0.9, sh_s11_flag, "s11 flag", fade_in=0.4))
    S.append(Shot(a(68) + 0.9, a(68, "Chiar") - 0.2, sh_s11_square, "s11 square", fade_in=0.5))
    S.append(Shot(a(68, "Chiar") - 0.2, a(69) - 0.3, sh_s11_praline, "s11 praline", fade_in=0.4))
    S.append(Shot(a(69) - 0.3, a(70, "Într") - 0.2, sh_s11_wash, "s11 wash", fade_in=0.5))
    S.append(Shot(a(70, "Într") - 0.2, a(71) - 0.3, sh_s11_rules, "s11 rules", fade_in=0.5))
    S.append(Shot(a(71) - 0.3, a(71, "Apoi") - 0.2, sh_s12_clean, "s12 clean", fade_in=0.5))
    S.append(Shot(a(71, "Apoi") - 0.2, a(71, "Pe urmă") - 0.2, sh_s12_sort, "s12 sort", fade_in=0.4))
    S.append(Shot(a(71, "Pe urmă") - 0.2, a(73) - 0.3, sh_s12_roast, "s12 roast", fade_in=0.4))
    S.append(Shot(a(73) - 0.3, a(74) - 0.3, sh_s12_aroma, "s12 aroma", fade_in=0.4))
    S.append(Shot(a(74) - 0.3, a(74, "Le măcinăm") - 0.2, sh_s13_crack, "s13 crack", fade_in=0.5))
    S.append(Shot(a(74, "Le măcinăm") - 0.2, a(75) - 0.3, sh_s13_grind, "s13 grind", fade_in=0.4))
    S.append(Shot(a(75) - 0.3, a(78) - 0.3, sh_s13_taste, "s13 taste", fade_in=0.4))
    S.append(Shot(a(78) - 0.3, a(79) - 0.3, sh_s13_press, "s13 press", fade_in=0.4))
    S.append(Shot(a(79) - 0.3, a(80) - 0.3, sh_s14_recipe, "s14 recipe", fade_in=0.5))
    S.append(Shot(a(80) - 0.3, a(81) - 0.3, sh_s14_wrapper, "s14 wrapper", fade_in=0.4))
    S.append(Shot(a(81) - 0.3, a(82) - 0.3, sh_s14_sources, "s14 sources", fade_in=0.4))
    S.append(Shot(a(82) - 0.3, a(84, "Ciocolata") - 0.2, sh_s15_guess, "s15 guess", fade_in=0.5))
    S.append(Shot(a(84, "Ciocolata") - 0.2, a(86, "Pe ambalaj") - 0.2, sh_s15_types, "s15 types", fade_in=0.4))
    S.append(Shot(a(86, "Pe ambalaj") - 0.2, a(87) + 0.5, sh_s15_percent, "s15 percent", fade_in=0.4))
    S.append(Shot(a(87) + 0.5, a(88) - 0.3, sh_s16_refine, "s16 refine", fade_in=0.5))
    S.append(Shot(a(88) - 0.3, a(91) - 0.3, sh_s16_conche, "s16 conche", fade_in=0.4))
    S.append(Shot(a(91) - 0.3, a(92) - 0.3, sh_s17_temper, "s17 temper", fade_in=0.5))
    S.append(Shot(a(92) - 0.3, a(93) - 0.3, sh_s17_crac, "s17 crac", fade_in=0.4))
    S.append(Shot(a(93) - 0.3, a(94) - 0.3, sh_s17_pour, "s17 pour", fade_in=0.4))
    S.append(Shot(a(94) - 0.3, a(97) - 0.3, sh_s17_cool, "s17 cool", fade_in=0.4))
    S.append(Shot(a(97) - 0.3, a(98) - 0.3, sh_s17_demold, "s17 demold", fade_in=0.4))
    S.append(Shot(a(98) - 0.3, a(99) - 0.3, sh_s18_pack, "s18 pack", fade_in=0.5))
    S.append(Shot(a(99) - 0.3, h0, sh_s18_bye, "s18 bye", fade_in=0.4))
    S.append(Shot(h0, h1, sh_map_home, "map home", fade_in=0.5))
    return S
