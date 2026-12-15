"""PART I – scenes 1–4 (Romania, the globe, Ghana, Ecuador). Every visual is anchored on its spoken word."""
import math, random
import numpy as np
import skia
from .gfx import font
from .gfx import (W, H, C, mix, darker, lighter, catmull, poly, ellipse, rrect, capsule, union, inter, diff, fill,
                  stroke, cel, flat, lin_grad, rad_grad, grad_paint, blurred, LINE, draw_text, ease, ease_out_back,
                  noise_paint, soft_light, lerp)
from .director import Ctx, Shot, Track, act, data
from .characters import Andrei, Kofi, Sofia, Pedro, Marie, Extra
from .puppet import Pose
from .envs import (romania_room, romania_desk, to_screen, layer, sky, ghana_street, crowd, ghana_school,
                   ecuador_andes, hummingbird, plantation, plantation_fg_tree)
from .world import (draw_globe, globe_point, ortho, label_pill, passport_stamp, draw_flag, arrow, step_badge,
                    journal_page, ROUTE_RO_GH, ROUTE_GH_EC, CITIES, star_shape)
from .props import (chocolate_bar, cocoa_pod, cocoa_pod_open, cocoa_tree, cocoa_bean, leaf, fruit, palm_tree,
                    mountain, cloud, house, snowflakes, cocoa_flower, banana_plant)
from .props2 import *
from .common import *

A_WIN, A_TRV = Andrei("A"), Andrei("B")
KOFI, KOFI_S = Kofi("casual"), Kofi("school")
SOFIA = Sofia("boots")
SOFIA_S = Sofia("sneakers")
PEDRO = Pedro()


def T(ctx, line, key=None, occ=0, end=False):
    return ctx.at(line, key, occ, end)


# =====================================================================================================
# SCENE 1 – Totul începe cu o tabletă de ciocolată
# =====================================================================================================
def sh_intro(c, ctx, t):
    title_card(c, t, "Călătorie în lumea ciocolatei", "De la arborele de cacao la tableta de ciocolată",
               alpha=1 - ramp(t, 5.0, 0.9))


def room(c, ctx, t, cam, figure=None, desk=True, globe_lon=15, globe_kw=None):
    romania_room(c, t=ctx.T, cam=cam)
    if figure:
        layer(c, cam, 1.0)
        figure(c)
        c.restore()
    if desk:
        romania_desk(c, t=ctx.T, cam=cam, globe_lon=globe_lon, **(globe_kw or {}))


def sh_s1_hello(c, ctx, t):
    L = 0
    tb = T(ctx, 0, "tabletă")
    cam = cam_lerp({"x": -260, "zoom": 1.18}, {"x": -60, "zoom": 1.34}, eramp(ctx.T, T(ctx, 0, "Afară") - 0.6, 3.0))
    cam = cam_lerp(cam, {"x": -10, "zoom": 1.5, "y": -40}, eramp(ctx.T, tb - 0.3, 1.4))
    tr = Track([
        (T(ctx, 0) - 0.4, dict(armR=(150, 40), handR="wave", armL=(8, 12), turn=0.1, smile=1.0, brows=0.4, blink=0.0,
                             head_tilt=0)),
        (T(ctx, 0, "doua") + 0.1, dict(armR=(40, 120), handR="open", armL=(10, 14))),
        (T(ctx, 0, "Afară") - 0.3, dict(armR=(8, 12), turn=-0.4, look=(-0.9, -0.2), smile=0.7)),
        (T(ctx, 0, "iar") - 0.2, dict(turn=0.15, look=(0.2, 0.0))),
        (tb - 0.25, dict(armR=(14, 118), handR="hold", armL=(10, 20), smile=1.0, brows=0.8, look=(0.4, 0.3))),
        (T(ctx, 0, "Mmm") - 0.1, dict(armR=(8, 150), head_tilt=-6, blink=1.0, smile=1.0, brows=0.6)),
        (T(ctx, 0, "miros") + 0.4, dict(blink=0.0, head_tilt=4)),
    ], ease_dur=0.45)
    X, Y, SC = 1010, 1040, 1.05

    def fig(cv):
        p = act(ctx, "Andrei", track=tr)
        A_WIN.draw(cv, X, Y, SC, p)
        if ctx.T >= tb - 0.3:
            hx, hy = A_WIN.hand_pos(X, Y, SC, p, "R")
            k = ease_out_back(ramp(ctx.T, tb - 0.3, 0.4))
            cv.save(); cv.translate(hx + 18, hy - 6); cv.scale(k, k)
            chocolate_bar(cv, 0, 0, 128, 58, kind="milk", angle=-14)
            cv.restore()
            # smell curls
            sm = ramp(ctx.T, T(ctx, 0, "Mmm"), 0.5)
            if sm > 0:
                for k2 in range(3):
                    ph = ctx.T * 1.4 + k2 * 0.33
                    yy = hy - 40 - (ph % 1.0) * 120
                    xx = hx + 10 + k2 * 16 + math.sin(ph * 6) * 10
                    cv.drawPath(catmull([(xx, yy + 30), (xx + 12, yy + 15), (xx - 8, yy), (xx + 6, yy - 15)],
                                        closed=False), stroke("#c8894f", 5, int(200 * sm * (1 - (ph % 1.0)))))

    room(c, ctx, t, cam, fig)
    # labels
    sx, sy = to_screen(cam, 0.25, 560, 300)
    label_pill(c, "Afară ninge", 520, 230, 42, appear=ctx.ap(0, "ninge"))
    if ctx.T >= tb:
        p = act(ctx, "Andrei", track=tr)
        hx, hy = A_WIN.hand_pos(X, Y, SC, p, "R")
        label_pill(c, "tabletă de ciocolată", 1480, 330, 44, appear=ctx.ap(0, "tabletă"),
                   pointer=to_screen(cam, 1.0, hx + 60, hy - 20))
    scene_title(c, ctx.T - T(ctx, 0), "1. Totul începe cu o tabletă de ciocolată")


def wrapper_back(c, x, y, w, h, ctx):
    """big close-up of the back of the wrapper with the ingredient list."""
    c.save(); c.translate(x, y)
    body = rrect(-w / 2, -h / 2, w, h, 18)
    c.drawPath(shifted_(body, 10, 18), blurred("#000000", 20, 110))
    cel(c, body, "#f3e3c2", lw=4, sdist=16, shadow="#d8bf92")
    c.save(); c.clipPath(body, doAntiAlias=True)
    c.drawRect(skia.Rect(-w / 2, -h / 2, w / 2, -h / 2 + 46), fill("#8a3a22"))
    c.drawRect(skia.Rect(-w / 2, h / 2 - 46, w / 2, h / 2), fill("#8a3a22"))
    c.drawPaint(noise_paint(0.03, 3, 3, 0.12, blend=skia.BlendMode.kMultiply))
    # foil crinkle lines
    for k in range(6):
        c.drawLine(-w / 2 + k * w / 6 + 20, -h / 2 + 46, -w / 2 + k * w / 6 + 40, h / 2 - 46, stroke("#e8d4aa", 2))
    c.restore()
    # small print (unreadable lines) until Andrei starts reading
    fine = 1 - ctx.ap(1, "Ingrediente", 0.4)
    if fine > 0:
        for k in range(6):
            ln = (0.82, 0.6, 0.74, 0.5, 0.68, 0.4)[k]
            y = -h / 2 + 140 + k * 62
            p_ = skia.Path(); p_.moveTo(-w / 2 + 90, y)
            for j in range(1, 30):
                x = -w / 2 + 90 + (w - 180) * ln * j / 29
                p_.lineTo(x, y + 4 * math.sin(j * 2.1 + k))
            c.drawPath(p_, stroke("#8a6a4a", 7, int(150 * fine)))
    draw_text(c, "Ingrediente:", -w / 2 + 90, -h / 2 + 160, 84, "#6b2a14", weight=800, align="left",
              ) if ctx.ap(1, "Ingrediente", 0.3) > 0 else None
    items = [("zahăr", "zahăr"), ("masă de cacao", "masă"), ("unt de cacao", "unt"), ("lapte praf", "lapte")]
    cacao_hit = ctx.ap(1, "Cacao", 0.5)
    for i, (txt, key) in enumerate(items):
        k = ctx.ap(1, key, 0.35)
        if k <= 0:
            continue
        yy = -h / 2 + 285 + i * 100
        xx = -w / 2 + 140 - (1 - ease(k)) * 40
        c.saveLayerAlpha(None, int(255 * k))
        c.drawCircle(xx - 30, yy - 18, 9, fill("#8a3a22"))
        draw_text(c, txt, xx, yy, 74, "#4a2010", name="Nunito", weight=800, align="left")
        c.restore()
        if "cacao" in txt and cacao_hit > 0:
            # hand-drawn circle around "cacao"
            fnt = font(74, "Nunito", 800)
            cx = xx + fnt.measureText(txt[:-5]) + fnt.measureText("cacao") / 2
            p = skia.Path()
            p.addOval(skia.Rect(cx - 130, yy - 70, cx + 130, yy + 26))
            m = skia.PathMeasure(p, False); seg = skia.Path()
            m.getSegment(0, m.getLength() * cacao_hit, seg, True)
            c.drawPath(seg, stroke("#d8322a", 7))
    c.restore()


def shifted_(p, dx, dy):
    q = skia.Path(p); q.offset(dx, dy); return q


def sh_s1_wrapper(c, ctx, t):
    # warm table top
    c.drawRect(skia.Rect(0, 0, W, H), grad_paint(rad_grad((W / 2, H / 2), W * 0.75, ["#b07a4a", "#7a4a26", "#4a2a14"])))
    c.drawPaint(noise_paint(0.004, 3, 9, 0.25, blend=skia.BlendMode.kMultiply))
    for k in range(9):
        c.drawLine(0, 80 + k * 120, W, 60 + k * 120, stroke("#5a3218", 3, 80))
    flip = eramp(ctx.T, T(ctx, 1, "Pe") - 0.2, 0.8)
    zoom = 0.85 + 0.15 * eramp(ctx.T, T(ctx, 1, "Ingrediente") - 0.5, 1.0) + 0.02 * t
    c.save(); c.translate(W / 2, H / 2); c.scale(zoom, zoom); c.translate(-W / 2, -H / 2)
    if flip < 0.5:
        sx = 1 - flip * 2
        c.save(); c.translate(W / 2, H / 2); c.scale(max(0.02, sx), 1)
        chocolate_bar(c, 0, 0, 1000, 450, kind="milk", angle=0)
        c.restore()
    else:
        sx = (flip - 0.5) * 2
        c.save(); c.translate(W / 2, H / 2); c.scale(max(0.02, sx), 1); c.translate(-W / 2, -H / 2)
        wrapper_back(c, W / 2, H / 2, 1060, 700, ctx)
        c.restore()
    c.restore()
    # Andrei's little reading voice-over cue: magnifier
    if ctx.ap(1, "Cacao", 0.4) > 0:
        k = ctx.ap(1, "Cacao", 0.4)
        c.save(); c.translate(1640, 300); c.rotate(12); c.scale(ease_out_back(k), ease_out_back(k))
        draw_text(c, "?", 0, 80, 300, "#ffd27a", weight=800)
        c.restore()


def q_icon(c, kind, x, y, s, t):
    if kind == "q":
        draw_text(c, "?", x, y + 50 * s, 170 * s, "#c8473a", weight=800)
    elif kind == "plant":
        c.drawLine(x, y + 50 * s, x, y - 10 * s, stroke("#3f7a2a", 8 * s))
        leaf(c, x, y + 10 * s, 50 * s, -150, color="#5f9a3a", width=0.5, lw=2)
        leaf(c, x, y - 4 * s, 56 * s, -30, color="#5f9a3a", width=0.5, lw=2)
        c.drawPath(rrect(x - 40 * s, y + 46 * s, 80 * s, 30 * s, 8 * s), fill("#a8643a"))
    elif kind == "fruit":
        cocoa_pod(c, x, y, 110 * s, angle=-70, color="orange", lw=2.6, stalk=True)
    elif kind == "globe":
        draw_globe(c, x, y, 52 * s, lon0=10 + t * 30, lat0=20, equator=0.0, stand=False)
    elif kind == "garden":
        garden(c, x, y + 50 * s, 0.42 * s)
    elif kind == "factory":
        b = union(rrect(x - 60 * s, y - 10 * s, 120 * s, 60 * s, 4), poly([(x - 60 * s, y - 10 * s), (x - 20 * s, y - 40 * s),
                                                                           (x - 20 * s, y - 10 * s), (x + 20 * s, y - 40 * s),
                                                                           (x + 20 * s, y - 10 * s), (x + 60 * s, y - 40 * s),
                                                                           (x + 60 * s, y - 10 * s)]))
        cel(c, rrect(x + 30 * s, y - 80 * s, 20 * s, 60 * s, 3), "#9aa0a8", lw=2.4)
        cel(c, b, "#d8dce2", lw=2.6)
        for k in range(3):
            c.drawCircle(x + 40 * s + k * 8 * s, y - 92 * s - k * 14 * s, (6 + k * 4) * s, fill("#ffffff", 200))
        c.drawPath(rrect(x - 10 * s, y + 20 * s, 20 * s, 30 * s, 3), fill("#6b3a1e"))
    elif kind == "bar":
        chocolate_bar(c, x, y, 130 * s, 60 * s, kind="milk", angle=-10)


def sh_s1_questions(c, ctx, t):
    cam = cam_lerp({"x": 60, "zoom": 1.55, "y": -60}, {"x": 30, "zoom": 1.62, "y": -70}, ramp(t, 0, 12))
    X, Y, SC = 900, 1040, 1.05
    tr = Track([
        (T(ctx, 1, "Ce"), dict(armL=(22, 150), handL="point", armR=(14, 118), handR="hold", expr="think", turn=0.25,
                                look=(0.5, -0.6), brows=0.3, smile=0.2)),
        (T(ctx, 1, "Crește") - 0.2, dict(expr=None, brows=1.0, look=(-0.6, -0.5), turn=-0.2, smile=0.5)),
        (T(ctx, 1, "cine") - 0.2, dict(armL=(60, 70), handL="open", look=(0.6, -0.4), turn=0.3, brows=0.8)),
        (T(ctx, 1, "Cum") - 0.1, dict(armL=(22, 150), handL="point", expr="think", look=(0.2, -0.7), brows=0.2)),
    ])

    def fig(cv):
        p = act(ctx, "Andrei", track=tr)
        A_WIN.draw(cv, X, Y, SC, p)
        hx, hy = A_WIN.hand_pos(X, Y, SC, p, "R")
        chocolate_bar(cv, hx + 18, hy - 6, 128, 58, kind="milk", angle=-14)

    room(c, ctx, t, cam, fig)
    head = to_screen(cam, 1.0, X, Y - 470)
    bubbles = [("q", 1, "Ce", (420, 250), None),
               ("plant", 1, "plantă", (330, 560), "plantă?"),
               ("fruit", 1, "fruct", (640, 170), "fruct?"),
               ("globe", 1, "unde", (1350, 190), "De unde?"),
               ("garden", 1, "grădina", (1600, 470), "în grădină?"),
               ("factory", 1, "cine", (1300, 760), "Cine?"),
               ("bar", 1, "tabletă", (1650, 800), "Cum?")]
    for kind, ln, key, (bx, by), lab in bubbles:
        k = ctx.ap(ln, key, 0.45)
        if k <= 0:
            continue
        wob = math.sin(ctx.T * 1.5 + bx) * 6
        if thought_bubble(c, bx, by + wob, 270, 230, appear=k, tail=head if kind == "q" else None):
            c.save(); c.translate(bx, by + wob); kk = ease_out_back(min(1, k)); c.scale(kk, kk); c.translate(-bx, -by - wob)
            q_icon(c, kind, bx, by + wob - (14 if lab else 0), 1.0, ctx.T)
            if lab:
                draw_text(c, lab, bx, by + wob + 88, 34, "#5a3320", weight=700)
            c.restore()


def sh_s1_pack(c, ctx, t):
    cam = {"x": -120, "zoom": 1.3, "y": -20}
    X, Y, SC = 760, 1040, 1.05
    tr = Track([
        (T(ctx, 2), dict(armL=(150, 40), armR=(150, 40), handL="fist", handR="fist", smile=1.0, brows=0.8, turn=0.0)),
        (T(ctx, 2, "Știți"), dict(armL=(10, 14), armR=(60, 90), handR="point", turn=0.3, look=(0.3, 0), brows=0.6)),
        (T(ctx, 2, "rucsacul") - 0.2, dict(armR=(80, 30), handR="open", turn=0.45, look=(0.9, 0.1))),
        (T(ctx, 2, "jurnalul") + 0.5, dict(armR=(14, 20), handR="open", turn=0.2)),
    ])
    jump = max(0.0, math.sin(min(1.0, max(0.0, (ctx.T - T(ctx, 2, "răbdare")) / 0.45)) * math.pi)) * 40

    def fig(cv):
        p = act(ctx, "Andrei", track=tr)
        A_WIN.draw(cv, X, Y - jump, SC, p)

    room(c, ctx, t, cam, fig, desk=True)
    # items line up on the right, then fly into the backpack
    items = [("rucsacul", "rucsac"), ("harta", "harta lumii"), ("globul", "glob"), ("jurnalul", "jurnal")]
    fly = eramp(ctx.T, T(ctx, 2, "Plecăm") - 0.9, 0.8)
    bx, by = 1330, 560
    slots = [(bx, by), (1680, 270), (1700, 600), (1660, 880)]
    pk = ctx.ap(2, "rucsacul", 0.5) * (1 - eramp(ctx.T, T(ctx, 2, "Plecăm") - 0.2, 0.5))
    if pk > 0:
        c.saveLayerAlpha(None, int(255 * pk))
        r = skia.RRect.MakeRectXY(skia.Rect(1100, 90, 1880, 1010), 40, 40)
        c.drawRRect(r, blurred("#000000", 16, 90))
        c.drawRRect(r, fill("#fff6e4", 235))
        c.drawRRect(r, stroke("#c8873f", 5))
        c.restore()
    for i, (key, lab) in enumerate(items):
        k = ctx.ap(2, key, 0.45)
        if k <= 0:
            continue
        x, y = slots[i]
        if i and fly > 0:
            x, y = lerp(x, bx, fly), lerp(y, by - 80, fly)
        s = (1.0 - 0.7 * fly) if i else 1.0
        kk = ease_out_back(min(1, k)) * s
        c.save(); c.translate(x, y); c.scale(kk, kk)
        if i == 0:
            backpack(c, 0, 60, 1.45, open_=ramp(ctx.T, T(ctx, 2, "harta"), 0.4) * (1 - fly))
        elif i == 1:
            folded_map(c, 0, 0, 290, 190, rot=-6)
        elif i == 2:
            draw_globe(c, 0, -20, 110, lon0=20 + ctx.T * 20, lat0=20, equator=0.5, stand=True)
        else:
            journal_closed(c, 0, 0, 220, 280, rot=6)
        c.restore()
        if i == 0:
            label_pill(c, lab, x, by + 300, 42, appear=k * (1 - fly))
        elif fly < 0.35:
            label_pill(c, lab, x, y + (150 if i != 2 else 175) * s, 42, appear=k * (1 - fly / 0.35))


def sh_s1_go(c, ctx, t):
    """imaginary journey around the world: plane loops around a big globe; 'Veniți cu mine?' -> 'Am pornit!'"""
    sky_ = grad_paint(rad_grad((W / 2, H / 2), W * 0.8, ["#2e5d8e", "#183a62", "#0e2240"]))
    c.drawRect(skia.Rect(0, 0, W, H), sky_)
    rnd = random.Random(2)
    for k in range(140):
        x, y = rnd.uniform(0, W), rnd.uniform(0, H)
        c.drawCircle(x, y, rnd.uniform(0.8, 2.4), fill("#ffffff", int(120 + 100 * math.sin(ctx.T * 2 + k))))
    go = T(ctx, 2, "pornit")
    zoom = 1 + 2.5 * eramp(ctx.T, go - 0.1, 0.9)
    c.save(); c.translate(W / 2, H / 2); c.scale(zoom, zoom); c.translate(-W / 2, -H / 2)
    draw_globe(c, W / 2, H / 2 + 20, 330, lon0=20 + ctx.T * 14, lat0=18, equator=0.0, stand=False)
    # plane orbit
    a = ctx.T * 1.3
    px, py = W / 2 + math.cos(a) * 470, H / 2 + 20 + math.sin(a) * 170
    front = math.sin(a) > 0
    if front:
        paper_plane(c, px, py, 2.2, math.degrees(math.atan2(math.cos(a) * 170, -math.sin(a) * 470)))
    c.restore()
    label_pill(c, "o călătorie imaginară", W / 2, 120, 50, appear=ctx.ap(2, "imaginară"))
    label_pill(c, "secretul ciocolatei", W / 2, 960, 46, appear=ctx.ap(2, "secretul"), bg="#ffe7b8")
    # Andrei invites from the corner
    p = act(ctx, "Andrei", base=dict(turn=-0.3, armR=(95, 40), handR="open", smile=1.0, brows=0.7, look=(-0.6, 0)))
    c.save()
    k = eramp(ctx.T, T(ctx, 2, "Veniți") - 0.4, 0.5) * (1 - eramp(ctx.T, go - 0.2, 0.4))
    if k > 0:
        c.translate(0, (1 - k) * 420)
        A_TRV  # noqa
        A_WIN.draw(c, 1580, 1300, 1.3, p)
    c.restore()
    flash_white(c, ramp(ctx.T, go + 0.5, 0.25) * (1 - ramp(ctx.T, go + 0.75, 0.3)))


# =====================================================================================================
# SCENE 2 – Unde crește arborele de cacao?
# =====================================================================================================
def globe_partial_equator(c, cx, cy, r, lon0, lat0, prog, t):
    lons = np.linspace(-180, 180, 361)
    x, y, v = ortho(lons, np.zeros(361), lon0, lat0)
    pts = [(cx + a * r, cy - b * r) for a, b, vv in zip(x, y, v) if vv > 0]
    if len(pts) < 3:
        return
    pts.sort(key=lambda p: p[0])
    n = max(2, int(len(pts) * prog))
    pth = poly(pts[:n], closed=False)
    c.drawPath(pth, stroke("#ffffff", 12, 150))
    p = stroke("#d33a2c", 7)
    c.drawPath(pth, p)
    if prog < 1:
        c.drawCircle(pts[n - 1][0], pts[n - 1][1], 12, fill("#ffd27a"))


def eye_icon(c, x, y, s):
    e = catmull([(x - s, y), (x, y - s * 0.6), (x + s, y), (x, y + s * 0.6)], tension=0.4)
    cel(c, e, "#ffffff", lw=4, rim=False)
    c.drawCircle(x, y, s * 0.32, fill("#5a3a2a"))


def hand_icon(c, x, y, s, col="#f6cfb0"):
    palm = union(rrect(x - s * 0.5, y - s * 0.2, s, s * 0.9, s * 0.3),
                 *[rrect(x - s * 0.5 + k * s * 0.26, y - s * 0.9 + abs(k - 1.5) * s * 0.12, s * 0.22, s * 0.9, s * 0.11)
                   for k in range(4)],
                 rrect(x - s * 0.85, y, s * 0.5, s * 0.22, s * 0.11))
    cel(c, palm, col, lw=4, rim=False)


def sh_s2_globe(c, ctx, t):
    """Andrei at the globe; Romania, Europe; spin; equator 'belt'; imaginary line."""
    c.drawRect(skia.Rect(0, 0, W, H), grad_paint(rad_grad((1200, 450), 1300, ["#f1d3a0", "#c99868", "#7a4a2a"])))
    soft_light(c, 1500, 200, 900, "#ffe3a8", 120)
    # wall map + shelf hints
    c.drawRect(skia.Rect(0, 820, W, H), fill("#8a5a32"))
    c.drawRect(skia.Rect(0, 812, W, 826), fill("#6b4022"))
    spin0 = T(ctx, 3, "învârt")
    spin = eramp(ctx.T, spin0, 1.8)
    lon0 = 22 - 382 * spin
    lat0 = 26 - 14 * spin
    cx, cy, r = 1240, 470, 330
    hl = (("ROU", "#e0432f", ctx.ap(3, "România", 0.5) * (1 - 0.6 * spin)),)
    draw_globe(c, cx, cy, r, lon0=lon0, lat0=lat0, equator=0.0, highlight=hl, t=ctx.T, stand=True)
    eq = eramp(ctx.T, T(ctx, 3, "linia"), 2.2)
    if eq > 0:
        globe_partial_equator(c, cx, cy, r, lon0, lat0, eq, ctx.T)
    if spin < 0.05:
        rx, ry, vv = globe_point(cx, cy, r, 25, 45.8, lon0, lat0)
        pin(c, rx, ry, ctx.ap(3, "Aici", 0.4))
        label_pill(c, "România", rx + 180, ry - 120, 46, appear=ctx.ap(3, "România"), pointer=(rx, ry - 30))
        ex, ey, _ = globe_point(cx, cy, r, 10, 52, lon0, lat0)
        label_pill(c, "Europa", ex - 210, ey - 130, 44, appear=ctx.ap(3, "Europa"), bg="#e9f3ff", border="#4a7ab0")
    else:
        # spin motion lines
        a = (1 - abs(spin * 2 - 1)) * 255
        for k in range(4):
            c.drawArc(skia.Rect(cx - r - 40 - k * 16, cy - r * 0.4 - k * 8, cx + r + 40 + k * 16, cy + r * 0.4 + k * 8),
                      200, 60, False, stroke("#ffffff", 5, int(a * 0.6)))
    label_pill(c, "Ecuator", cx + r + 60, cy + 40, 52, appear=ctx.ap(3, "Ecuator"), bg="#ffe9e4", border="#d33a2c",
               pointer=(cx + r * 0.75, cy + 30))
    label_pill(c, "linie imaginară", cx, cy + r + 150, 46, appear=ctx.ap(3, "imaginară"))
    # can't see / can't touch icons
    for i, (key, occ, ic) in enumerate((("vedea", 0, "eye"), ("atinge", 0, "hand"))):
        k = ctx.ap(3, key, 0.4)
        if k > 0:
            x, y = 230 + i * 260, 300
            if card(c, x, y, 210, 210, appear=k):
                (eye_icon if ic == "eye" else hand_icon)(c, 0, 0, 62)
                cross_out(c, 0, 0, 70, ramp(ctx.T, T(ctx, 3, key) + 0.3, 0.5))
                c.restore()
    # Andrei points at the globe
    X, Y, SC = 330, 1300, 1.45
    tr = Track([(T(ctx, 3), dict(turn=0.45, armR=(95, 25), handR="point", look=(0.8, -0.2), smile=0.9, brows=0.5)),
                (spin0 - 0.2, dict(armR=(70, 60), handR="open")),
                (T(ctx, 3, "Vedeți"), dict(armR=(95, 25), handR="point", turn=0.4)),
                (T(ctx, 3, "Este"), dict(turn=0.0, armR=(20, 20), handR="open", look=(0, 0))),
                (T(ctx, 3, "oamenii"), dict(turn=0.3, armR=(60, 80), look=(0.5, 0)))])
    p = act(ctx, "Andrei", track=tr)
    k_in = 1 - eramp(ctx.T, T(ctx, 3, "vedea") - 0.6, 0.5) * (1 - eramp(ctx.T, T(ctx, 3, "Dar") - 0.6, 0.5))
    c.save(); c.translate(-(1 - k_in) * 500, 0)
    A_WIN.draw(c, X, Y, SC, p)
    c.restore()
    scene_title(c, ctx.T - T(ctx, 3), "2. Unde crește arborele de cacao?")


def equator_on_map(c, cam, prog, t, col="#d33a2c"):
    xs, ys = MAP.proj(np.linspace(-180, 180, 200), np.zeros(200), cam)
    n = max(2, int(200 * prog))
    pth = poly(list(zip(xs[:n].tolist(), ys[:n].tolist())), closed=False)
    c.drawPath(pth, stroke("#ffffff", 10, 140))
    p = stroke(col, 6)
    p.setPathEffect(skia.DashPathEffect.Make([18, 10], -t * 30))
    c.drawPath(pth, p)
    return xs[n - 1], ys[n - 1]


def hemi_tint(c, cam, north, south):
    xs, ys = MAP.proj(np.linspace(-180, 180, 200), np.zeros(200), cam)
    pts = list(zip(xs.tolist(), ys.tolist()))
    if north > 0:
        c.drawPath(poly([(-20, -20), (W + 20, -20)] + pts[::-1]), fill("#5aa0e8", int(100 * north)))
    if south > 0:
        c.drawPath(poly(pts + [(W + 20, H + 20), (-20, H + 20)]), fill("#f0a24a", int(100 * south)))


WORLD = (12.0, 8.0, 1.0)


def sh_s2_map(c, ctx, t):
    """paper map: equator drawn; hemispheres; 40.000 km; tropical zone; continents; cocoa countries."""
    cam = WORLD
    pencil = eramp(ctx.T, T(ctx, 3, "desenat"), 1.6)
    tropics = ctx.ap(5, "tropicală", 0.8)
    trop_fade = 1.0
    hl = []
    for iso, key, ln in (("CIV", "Coasta", 6), ("GHA", "Ghana", 6), ("ECU", "Ecuador", 6), ("BRA", "Brazilia", 6),
                         ("IDN", "Indonezia", 6)):
        hl.append((iso, "#c0532a", 0.85 * ctx.ap(ln, key, 0.5)))
    MAP.draw(c, cam, highlight=tuple(hl), tropics=tropics, equator=0.0, t=ctx.T)
    north = ctx.ap(4, "emisfera", 0.6) * (1 - ctx.ap(4, "emisfera", 0.6, occ=1) * 0.6) * (1 - ctx.ap(4, "Dacă", 0.6))
    south = ctx.ap(4, "emisfera", 0.6, occ=1) * (1 - ctx.ap(4, "Dacă", 0.6))
    hemi_tint(c, cam, north, south)
    hx, hy = equator_on_map(c, cam, pencil if ctx.T < T(ctx, 4) else 1.0, ctx.T)
    if ctx.T < T(ctx, 4):
        # pencil drawing the line
        c.save(); c.translate(hx, hy); c.rotate(-35)
        cel(c, rrect(0, -9, 160, 18, 4), "#f2c21c", lw=2.6, rim=False)
        c.drawPath(poly([(0, -9), (-26, 0), (0, 9)]), fill("#f3d9b0")); c.drawPath(poly([(-18, -3), (-26, 0), (-18, 3)]), fill(LINE))
        c.restore()
    label_pill(c, "Ecuator", 1690, map_pt(160, 0, cam)[1] - 50, 44, appear=ramp(ctx.T, T(ctx, 3, "desenat") + 1.4, 0.4),
               bg="#ffe9e4", border="#d33a2c")
    label_pill(c, "emisfera nordică", 520, 170, 52, appear=ctx.ap(4, "nordică") * (1 - ctx.ap(5, "zona", 0.5)),
               bg="#e3f0ff", border="#4a7ab0")
    arrow(c, 250, 230, 250, 110, color="#4a7ab0", w=8, progress=ctx.ap(4, "sus", 0.4) * (1 - ctx.ap(5, "zona", 0.5)))
    rx, ry = map_pt(26.1, 44.4, cam)
    pin(c, rx, ry, ctx.ap(4, "unde", 0.4))
    label_pill(c, "noi", rx + 70, ry - 70, 36, appear=ctx.ap(4, "noi", 0.4) * (1 - ctx.ap(5, "zona", 0.5)))
    label_pill(c, "emisfera sudică", 520, 900, 52, appear=ctx.ap(4, "sudică") * (1 - ctx.ap(5, "zona", 0.5)),
               bg="#fff0dc", border="#e07b1f")
    # 40.000 km: a dot travels all along the equator
    trip = eramp(ctx.T, T(ctx, 4, "lungul"), 3.0)
    if trip > 0 and ctx.T < T(ctx, 5, "zona"):
        xs, ys = MAP.proj(np.linspace(-180, 180, 200), np.zeros(200), cam)
        i = min(199, int(trip * 199))
        c.drawCircle(xs[i], ys[i], 16, fill("#ffd27a")); c.drawCircle(xs[i], ys[i], 16, stroke(LINE, 3))
        km = int(round(trip * 40000, -3))
        txt = f"≈ {km // 1000}.000 km" if km >= 1000 else "0 km"
        label_pill(c, txt if trip < 1 else "≈ 40.000 km", 960, 640, 60, appear=1.0, bg="#fff3c4")
    # tropical zone + climate icons
    label_pill(c, "zona tropicală", 300, map_pt(-160, 0, cam)[1] + 4, 46,
               appear=tropics * (1 - ctx.ap(6, "Cel", 0.5)), bg="#ffe7c4",
               border="#e07b1f")
    climate_off = ctx.ap(6, "Arborele", 0.5)
    for i, (key, kind) in enumerate((("soarele", "sun"), ("cald", "thermo"), ("plouă", "rain"))):
        k = ctx.ap(5, key, 0.4) * (1 - climate_off)
        if k > 0 and card(c, 1480 + i * 150, 150, 130, 130, appear=k):
            if kind == "sun":
                icon_sun(c, 0, 0, 30, ctx.T)
            elif kind == "thermo":
                icon_thermo(c, 0, 0, 44, 0.85)
            else:
                icon_rain(c, 0, -14, 50, ctx.T)
            c.restore()
    for name, lon, lat, key in (("Africa", 20, 12, "Africa"), ("America de Sud", -58, -14, "America"),
                                ("Asia", 95, 40, "Asia")):
        x, y = map_pt(lon, lat, cam)
        label_pill(c, name, x, y, 40, appear=ctx.ap(5, key) * (1 - ctx.ap(6, "Cel", 0.5) * 0.0))
    # cocoa countries (no ranking, no numbers)
    tree_k = ctx.ap(6, "Arborele", 0.5)
    if tree_k > 0 and card(c, 1700, 170, 230, 230, appear=tree_k):
        cocoa_tree(c, 0, 95, 180, seed=3, detail=0.6)
        c.restore()
    for iso, name, lon, lat, key, dx, dy in (("CIV", "Coasta de Fildeș", -5.5, 7.5, "Coasta", -260, -110),
                                             ("GHA", "Ghana", -1.0, 7.9, "Ghana", 90, -150),
                                             ("ECU", "Ecuador", -78, -1.5, "Ecuador", -200, -90),
                                             ("BRA", "Brazilia", -52, -10, "Brazilia", 60, 130),
                                             ("IDN", "Indonezia", 117, -2, "Indonezia", -40, 140)):
        k = ctx.ap(6, key, 0.45)
        x, y = map_pt(lon, lat, cam)
        if k > 0:
            cocoa_pod(c, x, y, 64 * ease_out_back(min(1, k)), angle=-80, color="orange", lw=2.4, stalk=False)
        label_pill(c, name, x + dx, y + dy, 40, appear=k, pointer=(x, y), bg="#fff0dc")


def sh_s2_needs(c, ctx, t):
    """what the cocoa tree needs: warmth, humid air, lots of rain."""
    cam = {"x": 80 - t * 12, "zoom": 1.15}
    plantation(c, t=ctx.T, cam=cam, rays=1.0, rain=ctx.ap(7, "ploaie", 1.0) * 0.8)
    plantation_fg_tree(c, t=ctx.T, cam=cam, x=960, h=880)
    for i, (key, kind, lab) in enumerate((("căldură", "sun", "căldură"), ("aer", "drop", "aer umed"),
                                          ("ploaie", "rain", "multă ploaie"))):
        k = ctx.ap(7, key, 0.45)
        x, y = 330 + i * 630, 200
        if i == 1:
            x, y = 1590, 520
        if i == 2:
            x, y = 330, 560
        if i == 0:
            x, y = 1500, 170
        if k > 0 and card(c, x, y, 250, 250, appear=k):
            if kind == "sun":
                icon_sun(c, 0, -10, 52, ctx.T)
            elif kind == "drop":
                icon_drop(c, 0, -14, 62)
            else:
                icon_rain(c, 0, -30, 80, ctx.T)
            draw_text(c, lab, 0, 100, 36, "#5a3320", weight=700)
            c.restore()


def sh_s2_winter(c, ctx, t):
    """why not in Romania: Andrei at the window, frost, the cocoa seedling would freeze."""
    cam = cam_lerp({"x": -330, "zoom": 1.25}, {"x": -380, "zoom": 1.32}, ramp(t, 0, 8))
    X, Y, SC = 1040, 1040, 1.05
    tr = Track([(T(ctx, 7, "Atunci"), dict(turn=-0.6, look=(-0.9, -0.2), expr="think", armL=(22, 150), handL="point",
                                            brows=0.3, smile=0.2)),
                (T(ctx, 7, "Pentru"), dict(expr=None, armL=(95, 20), handL="point", turn=-0.5, brows=0.6, smile=0.4)),
                (T(ctx, 7, "Iar"), dict(turn=0.1, look=(0.2, 0), armL=(10, 14), handL="open", smile=-0.3,
                                         brow_tilt=0.6))])

    def fig(cv):
        A_WIN.draw(cv, X, Y, SC, act(ctx, "Andrei", track=tr))

    room(c, ctx, t, cam, fig, desk=False)
    # cold thermometer + labels on window
    k = ctx.ap(7, "geroase", 0.4)
    if k > 0 and card(c, 250, 300, 190, 300, appear=k, bg="#eef6ff", border="#4a7ab0"):
        icon_thermo(c, 0, 10, 90, 0.12, col="#3a7ad8")
        draw_text(c, "ger", 0, 135, 36, "#2a4a7a", weight=800)
        c.restore()
    for i, (key, lab) in enumerate((("zăpadă", "zăpadă"), ("îngheț", "îngheț"))):
        k2 = ctx.ap(7, key, 0.4)
        if k2 > 0 and card(c, 560 + i * 280, 230, 230, 200, appear=k2, bg="#eef6ff", border="#4a7ab0"):
            icon_snowflake(c, 0, -20, 50, col="#7fb4f0", rot=ctx.T * 0.3)
            draw_text(c, lab, 0, 75, 34, "#2a4a7a", weight=800)
            c.restore()
    # seedling in snow, crossed out
    k3 = ctx.ap(7, "suportă", 0.5)
    if k3 > 0 and card(c, 1550, 330, 420, 420, appear=k3, bg="#f4f8fc", border="#4a7ab0"):
        c.drawRect(skia.Rect(-200, 90, 200, 200), fill("#ffffff"))
        c.drawLine(0, 110, 0, -40, stroke("#5f7a4a", 9))
        for a_ in (-150, -30, -110, -70):
            leaf(c, 0, -10 + (a_ % 3) * 10, 70, a_, color="#6f8a6a", width=0.45, lw=2, droop=0.6)
        for k4 in range(16):
            icon_snowflake(c, -170 + (k4 * 53) % 340, -170 + ((k4 * 97) % 260) + (ctx.T * 30 % 40), 9, col="#ffffff",
                           a=220, rot=k4)
        cross_out(c, 0, 0, 160, ramp(ctx.T, T(ctx, 7, "frigul"), 0.6))
        c.restore()


def sh_s2_africa(c, ctx, t):
    """'Prima oprire: Africa!' – map zooms toward Africa."""
    f = eramp(ctx.T, T(ctx, 7, "trebuie"), 3.0)
    cam = map_cam_lerp(WORLD, (12, 10, 1.8), f)
    MAP.draw(c, cam, highlight=(("GHA", "#e0a030", ctx.ap(7, "Africa", 0.6)),), equator=0.7, t=ctx.T)
    x, y = map_pt(20, 5, cam)
    k = ctx.ap(7, "Africa", 0.4)
    if k > 0:
        pr = 120 + 30 * math.sin(ctx.T * 6)
        c.drawCircle(x, y, pr * ease_out_back(min(1, k)), stroke("#d8322a", 8, 200))
    label_pill(c, "Prima oprire: Africa!", W / 2, 300, 62, appear=ctx.ap(7, "Prima"), bg="#ffe7b8")
    rx, ry = map_pt(26.1, 44.4, cam)
    pin(c, rx, ry, 1.0)
    label_pill(c, "România", rx + 30, ry - 100, 36, appear=1.0)


def sh_map_ghana(c, ctx, t):
    route_shot(c, t, ROUTE_RO_GH, (14, 28, 1.6), (6, 22, 2.0), 4.0, "România", "Ghana", "Ghana", "#2f8a4a",
               hl=(("GHA", "#e0a030", ramp(t, 2.6, 0.5)),))


def build_s12(ctx0):
    c0 = ctx0
    S = []
    S.append(Shot(0, c0.hold_range("intro")[1], sh_intro, "intro"))
    S.append(Shot(c0.at(0), c0.at(1, "Stați") - 0.3, sh_s1_hello, "s1 hello", fade_in=0.8))
    S.append(Shot(c0.at(1, "Stați") - 0.3, c0.at(1, "Ce") - 0.3, sh_s1_wrapper, "s1 wrapper"))
    S.append(Shot(c0.at(1, "Ce") - 0.3, c0.at(2), sh_s1_questions, "s1 questions"))
    S.append(Shot(c0.at(2), c0.at(2, "Plecăm") - 0.4, sh_s1_pack, "s1 pack"))
    S.append(Shot(c0.at(2, "Plecăm") - 0.4, c0.at(3) - 0.0, sh_s1_go, "s1 go", fade_in=0.5))
    S.append(Shot(c0.at(3), c0.at(3, "Dar") + 0.6, sh_s2_globe, "s2 globe", fade_in=0.4))
    S.append(Shot(c0.at(3, "Dar") + 0.6, c0.at(7), sh_s2_map, "s2 map", fade_in=0.6))
    S.append(Shot(c0.at(7), c0.at(7, "Atunci") - 0.2, sh_s2_needs, "s2 needs", fade_in=0.5))
    S.append(Shot(c0.at(7, "Atunci") - 0.2, c0.at(7, "trebuie") - 0.3, sh_s2_winter, "s2 winter", fade_in=0.5))
    m0, m1 = c0.hold_range("map_ghana")
    S.append(Shot(c0.at(7, "trebuie") - 0.3, m0, sh_s2_africa, "s2 africa", fade_in=0.5))
    S.append(Shot(m0, m1, sh_map_ghana, "map ghana", fade_in=0.4))
    return S


def build():
    ctx0 = Ctx(0)
    from .part1b import build_s34
    S = build_s12(ctx0) + build_s34(ctx0)
    return S
