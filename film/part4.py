"""PART IV – scene 19: back home; the journal; recap; five questions with thinking pauses; sharing; the message;
closing card with all five characters."""
import math, random
import skia
from .gfx import (W, H, C, mix, darker, lighter, catmull, poly, ellipse, rrect, capsule, union, diff, fill, stroke, cel,
                  lin_grad, rad_grad, grad_paint, blurred, LINE, draw_text, ease, ease_out_back, noise_paint, lerp, font,
                  soft_light)
from .director import Shot, Track, act
from .characters import Andrei, Kofi, Sofia, Pedro, Marie, Extra
from .envs import layer, romania_room, to_screen, roaster, melanger
from .world import (label_pill, passport_stamp, arrow, progress_bar, draw_flag, journal_page, step_badge, ROUTE_RO_GH,
                    ROUTE_GH_EC, ROUTE_SHIP, ROUTE_BE_RO, CITIES, STAGES)
from .props import cocoa_pod, cocoa_pod_open, cocoa_bean, cocoa_tree, chocolate_bar, cloud, snowflakes, leaf
from .props2 import *
from .props3 import wooden_box, jute_sack, cargo_ship, calendar, aroma
from .props4 import *
from .common import *
from .part1 import A_WIN, KOFI, SOFIA, PEDRO, room

MARIE4 = Marie()
MARIE4.gloved = False
G = 1040


def wrap_lines(text, size, width, name="Baloo2", weight=800):
    f = font(size, name, weight)
    words, lines, cur = text.split(), [], ""
    for w_ in words:
        test = (cur + " " + w_).strip()
        if f.measureText(test) > width and cur:
            lines.append(cur)
            cur = w_
        else:
            cur = test
    if cur:
        lines.append(cur)
    return lines


# =====================================================================================================
# home + journal
# =====================================================================================================
def sh_s19_home(c, ctx, t):
    cam = cam_lerp({"x": -120, "zoom": 1.2}, {"x": -40, "zoom": 1.3}, ramp(t, 0, 3))
    tr = Track([(ctx.T - t, dict(armR=(150, 40), handR="wave", armL=(130, 40), handL="open", smile=1.0, brows=0.8))])

    def fig(cv):
        p = act(ctx, "Andrei", track=tr)
        A_WIN.draw(cv, 1000, 1040, 1.05, p)
        backpack(cv, 1240, 1000, 0.9)
    room(c, ctx, t, cam, fig, desk=False)
    label_pill(c, "Acasă!", 1000, 220, 64, appear=ramp(t, 0.2, 0.4), bg="#ffe7c4")
    passport_stamp(c, "România", W - 260, H - 230, 230, appear=1.0, color="#c0392b", rot=-8)
    scene_title(c, t, "19. Jurnalul, întrebările și mesajul final", t0=0.3, dur=3.0)


PAGES = [  # (word anchor in line 101, country, stamp colour, friends)
    ("plecat", "România", "#c0392b", ("Andrei",)),
    ("Ghana", "Ghana", "#2f8a4a", ("Kofi",)),
    ("Ecuador", "Ecuador", "#c0392b", ("Sofia", "Pedro")),
    ("Belgia", "Belgia", "#2f4c7e", ("Marie",)),
    ("iată", "România", "#c0392b", ("Andrei",)),
]
FIG = {"Andrei": (A_WIN, 0.42), "Kofi": (KOFI, 0.44), "Sofia": (SOFIA, 0.42), "Pedro": (PEDRO, 0.36),
       "Marie": (MARIE4, 0.36)}
FLAGS = {"România": "RO", "Ghana": "GH", "Ecuador": "EC", "Belgia": "BE"}


def journal_spread(c, ctx, i, x0, y0, w, h):
    key, country, col, friends = PAGES[i]
    journal_page(c, x0, y0, w, h)
    # left page: flag + stamp + country name
    lx = x0 + w / 4
    draw_flag(c, FLAGS[country], lx - 150, y0 + 110, 300, t=ctx.T, pole=False, shadow=False, wave=0.3)
    draw_text(c, country, lx, y0 + 420, 64, "#5a3320", weight=800)
    passport_stamp(c, country, lx, y0 + 560, 190, appear=1.0, color=col, rot=-10)
    # right page: friends standing on a pencil line
    rx = x0 + 3 * w / 4
    n = len(friends)
    for j, name in enumerate(friends):
        fig, sc = FIG[name]
        fx = rx + (j - (n - 1) / 2) * 250
        p = act(ctx, name, base=dict(turn=0.0, armR=(150, 40), handR="wave", smile=1.0), talk=0.0)
        if name != "Andrei":
            p["mouth"] = "X"
        fig.draw(c, fx, y0 + h - 90, sc * 1.7, p)
        draw_text(c, name, fx, y0 + h - 30, 40, "#2f4c7e", weight=800)
    c.drawLine(rx - 280, y0 + h - 88, rx + 280, y0 + h - 88, stroke("#8a6a4a", 3))


def sh_s19_journal(c, ctx, t):
    paper_bg(c, "#e9dcc4", "#d8c4a0")
    times = [ctx.at(101, k) - 0.3 for k, *_ in PAGES]
    i = 0
    for j, tt in enumerate(times):
        if ctx.T >= tt:
            i = j
    x0, y0, w, h = 200, 120, 1520, 860
    journal_spread(c, ctx, i, x0, y0, w, h)
    # page turn: a sheet sweeping right→left for 0.5 s after each change
    if i > 0:
        f = clamp01((ctx.T - times[i]) / 0.5)
        if f < 1:
            xm = x0 + w / 2
            xe = lerp(x0 + w, x0, ease(f))
            sheet = poly([(xm, y0), (xe, y0 - 30 * math.sin(f * math.pi)), (xe, y0 + h + 30 * math.sin(f * math.pi)),
                           (xm, y0 + h)])
            c.drawPath(sheet, fill("#fbf3df"))
            c.drawPath(sheet, stroke("#8a6a4a", 2))
    # route arrows label
    label_pill(c, "Jurnalul meu de călătorie", W / 2, 70, 46, appear=ramp(t, 0.2, 0.4), bg="#ffe7c4")
    k = ctx.ap(101, "Africa", 0.4)
    if i == 1:
        label_pill(c, "Africa", x0 + w / 4, y0 + 500 + 160, 40, appear=k)
    if i == 2:
        label_pill(c, "America de Sud", x0 + w / 4, y0 + 660, 40, appear=ctx.ap(101, "America"))
    if i == 3:
        cargo_ship(c, x0 + w / 4 + 200, y0 + 700, 0.16, ctx.T)


# =====================================================================================================
# recap of the whole process (line 102)
# =====================================================================================================
def mini_factory(c, x, y, s):
    c.save(); c.translate(x, y); c.scale(s, s)
    cel(c, poly([(-80, 60), (-80, -30), (-30, -60), (-30, -20), (20, -60), (20, -20), (80, -50), (80, 60)]), "#d8c8b0",
        lw=3, rim=False)
    c.drawRect(skia.Rect(40, -110, 64, -40), fill("#9aa6b0"))
    c.restore()


def step_icon(c, kind, x, y, t):
    if kind == "tree":
        cocoa_tree(c, x, y + 80, 170, seed=21, pods=[("yellow", 0.3, -1), ("red", 0.5, 1)], flowers=False, detail=0.6)
    elif kind == "warm":
        icon_sun(c, x - 40, y - 20, 34, t)
        c.drawLine(x - 90, y + 50, x + 90, y + 50, stroke("#d33a2c", 5))
        draw_text(c, "Ecuator", x + 20, y + 40, 24, "#d33a2c", weight=800)
    elif kind == "pod":
        cocoa_pod(c, x, y - 70, 140, angle=0, color="yellow", lw=2.4)
    elif kind == "beans":
        cocoa_pod_open(c, x, y, 150, color="orange", n_beans=9) if False else [
            cocoa_bean(c, x - 40 + k * 40, y + (k % 2) * 16, 22, stage="pulp", angle=k * 30) for k in range(3)]
    elif kind == "ferment":
        wooden_box(c, x, y + 70, 160, 90, fill_k=0.9, stage="mid", leaves=0.7, t=t)
    elif kind == "dry":
        icon_sun(c, x + 40, y - 40, 28, t)
        for k in range(5):
            cocoa_bean(c, x - 60 + k * 30, y + 40, 16, stage="dried", angle=k * 40)
    elif kind == "ship":
        cargo_ship(c, x, y + 30, 0.22, t)
    elif kind == "factory":
        mini_factory(c, x, y + 10, 1.0)
    elif kind == "clean":
        hands_icon(c, x, y, 1.0, t) if False else [cocoa_bean(c, x - 30 + k * 30, y + 10, 18, stage="dried", angle=k * 50)
                                                   for k in range(3)]
        sparkle(c, x + 50, y - 40, 24)
    elif kind == "roast":
        roaster(c, x, y + 10, 0.35, t)
    elif kind == "grind":
        cocoa_mass_bowl(c, x, y + 20, 0.8, t)
    elif kind == "mix":
        sugar_bowl(c, x - 40, y + 30, 0.5)
        milk_powder(c, x + 50, y + 20, 0.45)
    elif kind == "mold":
        mold_tray(c, x - 100, y + 30, 200, fill_k=1.0, t=t, n=2)
    elif kind == "cool":
        icon_snowflake(c, x, y, 50, col="#7fbfe8", rot=t * 0.5)
    elif kind == "pack":
        carton(c, x, y + 70, 150, 110, open_=0.0, label="CIOCOLATĂ")


RECAP = [("Arborele", "tree", "arborele de cacao"), ("calde", "warm", "zone calde"), ("culese", "pod", "culese"),
         ("scoase", "beans", "scoase"), ("fermentate", "ferment", "fermentate"), ("uscate", "dry", "uscate"),
         ("vaporul", "ship", "cu vaporul"), ("fabrică", "factory", "la fabrică"), ("curățate", "clean", "curățate"),
         ("prăjite", "roast", "prăjite"), ("măcinate", "grind", "măcinate"), ("amestecate", "mix", "zahăr și lapte"),
         ("turnate", "mold", "turnate în forme"), ("răcite", "cool", "răcite"), ("ambalate", "pack", "ambalate")]


def sh_s19_recap(c, ctx, t):
    paper_bg(c, "#f6ead2", "#ead6b2")
    n = len(RECAP)
    per_row = 8
    cw, ch = 210, 250
    for i, (key, kind, txt) in enumerate(RECAP):
        k = ctx.ap(102, key, 0.45)
        row, col = divmod(i, per_row)
        cols_in_row = per_row if row == 0 else n - per_row
        x = W / 2 + (col - (cols_in_row - 1) / 2) * (cw + 16)
        y = 330 + row * (ch + 110)
        if k <= 0:
            c.drawRoundRect(skia.Rect(x - cw / 2, y - ch / 2, x + cw / 2, y + ch / 2), 22, 22, stroke("#c8b090", 3))
            continue
        if card(c, x, y, cw, ch, appear=k):
            step_icon(c, kind, 0, -20, ctx.T)
            draw_text(c, txt, 0, ch / 2 - 26, 28 if len(txt) < 14 else 24, "#5a3320", weight=800)
            c.restore()
        if i < n - 1 and col < cols_in_row - 1:
            arrow(c, x + cw / 2 - 4, y, x + cw / 2 + 20, y, color="#c0532a", w=6, progress=ctx.ap(102, RECAP[i + 1][0], 0.3))
    label_pill(c, "Drumul ciocolatei", W / 2, 110, 56, appear=ramp(t, 0.2, 0.4), bg="#ffe7c4")
    # small badge: from the tree to the bar
    kf = ctx.ap(102, "ambalate", 0.8)
    if kf > 0:
        chocolate_bar(c, W / 2, 980, 300 * ease_out_back(min(1, kf)), 120 * ease_out_back(min(1, kf)), kind="milk")


# =====================================================================================================
# questions
# =====================================================================================================
QUESTIONS = [
    (104, "q1", "Pe ce continente se cultivă arborele de cacao? De ce are nevoie ca să crească?", "tree"),
    (105, "q2", "Unde se găsesc boabele de cacao? Ce se întâmplă cu ele după recoltare?", "beans"),
    (106, "q3", "Care sunt ingredientele ciocolatei? Ce tipuri de ciocolată cunoașteți?", "bars"),
    (107, "q4", "Ce au în comun copiii din țările pe care le-am vizitat?", "kids"),
    (108, "q5", "De ce trebuie să mâncăm ciocolată cu măsură?", "health"),
]


def sh_s19_turn(c, ctx, t):
    cam = cam_lerp({"x": -40, "zoom": 1.25}, {"x": -20, "zoom": 1.45, "y": -60}, eramp(t, 0, 3))
    tr = Track([(ctx.at(103), dict(armR=(70, 20), handR="point", look=(0, 0), turn=0.0, smile=1.0, brows=0.8)),
                (ctx.at(103, "Să"), dict(armR=(110, 120), handR="open", armL=(110, 120), handL="open", smile=1.0))])

    def fig(cv):
        p = act(ctx, "Andrei", base=dict(turn=0.0), track=tr)
        A_WIN.draw(cv, 960, 1040, 1.05, p)
    room(c, ctx, t, cam, fig, desk=False)
    label_pill(c, "Acum e rândul vostru!", W / 2, 200, 66, appear=ctx.ap(103, "rândul"), bg="#ffe7c4")


def q_hint(c, kind, x, y, t):
    if kind == "tree":
        cocoa_tree(c, x, y + 140, 300, seed=21, pods=[("yellow", 0.3, -1), ("red", 0.5, 1)], flowers=True, detail=0.7)
        icon_sun(c, x + 150, y - 120, 40, t)
        icon_rain(c, x - 150, y - 110, 70, t)
    elif kind == "beans":
        cocoa_pod_open(c, x, y, 220, color="orange", n_beans=11)
    elif kind == "bars":
        for i, kd in enumerate(("dark", "milk", "white")):
            chocolate_bar(c, x - 140 + i * 140, y + (i - 1) * 20, 120, 220, kind=kd, wrapper=False, angle=-90 + (i - 1) * 8)
    elif kind == "kids":
        for i, (fig, sc) in enumerate(((A_WIN, 0.5), (KOFI, 0.52), (SOFIA, 0.5))):
            p = act(Q_CTX[0], ("Andrei", "Kofi", "Sofia")[i], base=dict(armR=(150, 40), handR="wave", smile=1.0), talk=0.0)
            p["mouth"] = "X"
            fig.draw(c, x - 160 + i * 160, y + 230, sc, p)
        heart(c, x, y - 190, 40)
    elif kind == "health":
        chocolate_bar(c, x - 70, y - 20, 200, 90, kind="milk", wrapper=True, angle=-10)
        toothbrush(c, x + 90, y + 90, 1.0)


def toothbrush(c, x, y, s):
    c.save(); c.translate(x, y); c.rotate(-30); c.scale(s, s)
    cel(c, rrect(-120, -12, 200, 24, 12), "#4aa3e0", lw=2.6, rim=False)
    cel(c, rrect(70, -30, 60, 20, 6), "#ffffff", lw=2.2, rim=False)
    for k in range(6):
        c.drawLine(74 + k * 10, -30, 74 + k * 10, -12, stroke("#dfe6ec", 2))
    c.restore()


Q_CTX = [None]
SECOND = {104: ("nevoie", -0.5), 105: ("întâmplă", -0.5), 106: ("tipuri", -0.4)}


def thinking_ring(c, x, y, r, f, t):
    """soft 7-second thinking timer: a ring that fills, with three floating dots (no numbers, no pressure)."""
    c.drawCircle(x, y, r, fill("#fff8ea"))
    c.drawCircle(x, y, r, stroke("#e8d4b0", 14))
    p = skia.Path()
    p.addArc(skia.Rect(x - r, y - r, x + r, y + r), -90, 360 * clamp01(f))
    c.drawPath(p, stroke("#e0a030", 14))
    for k in range(3):
        yy = y + math.sin(t * 4 + k * 0.8) * 8
        c.drawCircle(x - 30 + k * 30, yy, 9, fill("#8a5a32"))


def make_q(i):
    line, hold, text, hint = QUESTIONS[i]

    def sh(c, ctx, t):
        Q_CTX[0] = ctx
        paper_bg(c, "#f6ead2", "#ead6b2")
        h0, h1 = ctx.hold_range(hold)
        q0 = ctx.at(line, "Pe" if line == 104 else None) if line != 107 else ctx.at(107, "au")
        in_hold = h0 <= ctx.T < h1
        # Andrei on the left (thinking during the pause)
        layer(c, {"x": 0, "zoom": 1.0}, 1.0)
        tr = Track([(q0 - 0.3, dict(armR=(60, 110), handR="open", look=(0.5, -0.2), smile=0.8, brows=0.8, turn=0.35)),
                    (h0 + 0.2, dict(armR=(30, 150), handR="fist", expr="think", look=(0.3, -0.7), brows=0.5,
                                    turn=0.2))])
        p = act(ctx, "Andrei", base=dict(turn=0.35), track=tr)
        A_WIN.draw(c, 300, G + 40, 1.0, p)
        c.restore()
        # question card
        kc = ramp(ctx.T, q0 - 0.4, 0.5)
        if card(c, 1120, 380, 1260, 480, appear=kc):
            step_badge(c, i + 1, -560, -170, r=46, appear=1.0)
            draw_text(c, f"Întrebarea {i + 1} din 5", -490, -152, 40, "#8a4b22", weight=800, align="left")
            # sentences appear as they are spoken
            sents = [s_.strip() + "?" for s_ in text.split("?") if s_.strip()]
            yy = -60
            for si, sent in enumerate(sents):
                ks = 1.0
                if si == 1:
                    key2, dl = SECOND[line]
                    ks = ctx.ap(line, key2, 0.4, delay=dl)
                lines = wrap_lines(sent, 54, 1080)
                for ln_ in lines:
                    if ks > 0:
                        draw_text(c, ln_, -540, yy, 54, "#3a2214", weight=800, align="left", a=int(255 * min(1, ks * 2)))
                    yy += 72
                yy += 14
            c.restore()
        kh = ramp(ctx.T, q0 + 0.4, 0.6)
        if kh > 0:
            c.save(); c.translate(1120, 820); s = ease_out_back(min(1, kh)) * 0.8; c.scale(s, s)
            q_hint(c, hint, 0, 0, ctx.T)
            c.restore()
        if in_hold or ctx.T >= h1:
            f = (ctx.T - h0) / (h1 - h0)
            a = ramp(ctx.T, h0, 0.4) * (1 - ramp(ctx.T, h1 - 0.3, 0.3))
            if a > 0:
                c.saveLayerAlpha(None, int(255 * a))
                thinking_ring(c, 1700, 860, 90, f, ctx.T)
                draw_text(c, "Gândiți-vă!", 1700, 1010, 44, "#8a4b22", weight=800)
                c.restore()
    return sh


# =====================================================================================================
# sharing with friends (line 109)
# =====================================================================================================
KIDS = [Extra(seed=501 + k, adult=False, palette="romania", outfit=o) for k, o in
        enumerate((("#d8462a", "#2f4c7e"), ("#3f8a4a", "#4a4a4a"), ("#2f6fb8", "#6b4426"), ("#e0a030", "#26335e")))]


def sh_s19_share(c, ctx, t):
    cam = {"x": 0, "zoom": 1.0}
    romania_room(c, t=ctx.T, cam=cam)
    split = ctx.at(109, "împărțim")
    pieces = ramp(ctx.T, ctx.at(109, "bucățică") - 0.2, 0.6)
    layer(c, cam, 1.0)
    xs = [260, 520, 1400, 1660]
    for k, kid in enumerate(KIDS):
        side = -1 if xs[k] < 960 else 1
        reach = ramp(ctx.T, ctx.at(109, "bucățică") + 0.2 + k * 0.25, 0.5)
        p = act(ctx, f"kid{k}", base=dict(turn=0.45 if side < 0 else -0.45, smile=0.9,
                                          armR=(30 + 50 * reach, 60 + 40 * reach) if side < 0 else (8, 10),
                                          armL=(30 + 50 * reach, 60 + 40 * reach) if side > 0 else (8, 10),
                                          handR="hold" if side < 0 else "open", handL="hold" if side > 0 else "open",
                                          look=(-0.5 * side, 0)))
        p["mouth"] = "X" if ctx.T < ctx.at(109, "Prieteni") + 0.5 else ("X" if (int(ctx.T * 3 + k) % 5) else "D")
        kid.draw(c, xs[k], G + 30, 1.0, p)
        if reach > 0.6:
            hx, hy = kid.hand_pos(xs[k], G + 30, 1.0, p, "R" if side < 0 else "L")
            chocolate_bar(c, hx, hy - 6, 50, 40, kind="milk", wrapper=False)
    tr = Track([(ctx.at(109), dict(armR=(80, 120), handR="hold", armL=(80, 120), handL="hold", smile=1.0, brows=0.8)),
                (split, dict(armR=(110, 90), armL=(110, 90))),
                (ctx.at(109, "Ciocolata"), dict(armR=(70, 30), handR="point", armL=(10, 14), handL="open", brows=0.6)),
                (ctx.at(109, "spălăm") - 0.2, dict(armR=(40, 150), handR="fist", armL=(10, 14))),
                (ctx.at(109, "nu", occ=1) - 0.2, dict(armR=(100, 60), handR="open", armL=(100, 60), handL="open"))])
    pa = act(ctx, "Andrei", base=dict(turn=0.0), track=tr)
    A_WIN.draw(c, 960, G + 20, 1.08, pa)
    if ctx.T < ctx.at(109, "Ciocolata"):
        hl = A_WIN.hand_pos(960, G + 20, 1.08, pa, "L")
        hr = A_WIN.hand_pos(960, G + 20, 1.08, pa, "R")
        mx, my = (hl[0] + hr[0]) / 2, (hl[1] + hr[1]) / 2
        if ctx.T < split:
            chocolate_bar(c, mx, my - 20, 260, 110, kind="milk", wrapper=False)
        else:
            n = 6
            sp = ease(clamp01((ctx.T - split) / 0.4))
            for j in range(n):
                chocolate_bar(c, mx - 110 + j * 44 + (j - 2.5) * 10 * sp, my - 20 - abs(j - 2.5) * 4 * sp, 42, 110,
                              kind="milk", wrapper=False)
    c.restore()
    label_pill(c, "Am adus ciocolată!", W / 2, 180, 54, appear=ctx.ap(109, "adus") * (1 - ctx.ap(109, "Câte", 0.4)),
               bg="#ffe7c4")
    label_pill(c, "câte o bucățică pentru fiecare", W / 2, 180, 52, appear=ctx.ap(109, "Câte") * (1 - ctx.ap(109, "Ciocolata", 0.4)),
               bg="#fff3c4")
    items = [("zahăr", "are mult zahăr", "sugar"), ("măsură", "o mâncăm cu măsură", "ok"),
             ("spălăm", "ne spălăm pe dinți", "brush"), ("aruncăm", "nu aruncăm nimic", "heart")]
    for j, (key, txt, ic) in enumerate(items):
        k = ctx.ap(109, key, 0.5)
        if k <= 0:
            continue
        x = 300 + j * 440
        if card(c, x, 220, 400, 200, appear=k):
            if ic == "sugar":
                sugar_cube(c, -120, 0, 70, rot=10)
            elif ic == "ok":
                check_mark(c, -120, 0, 40)
            elif ic == "brush":
                toothbrush(c, -135, 10, 0.5)
            else:
                heart(c, -120, 0, 40)
            for li, ln_ in enumerate(wrap_lines(txt, 36, 220)):
                draw_text(c, ln_, -60, -10 + li * 44, 36, "#5a3320", weight=800, align="left")
            c.restore()
    label_pill(c, "în fiecare bucățică e munca multor oameni", W / 2, 400, 46, appear=ctx.ap(109, "munca"),
               bg="#ffe7c4")


# =====================================================================================================
# the message (line 110)
# =====================================================================================================
ALL_ROUTE = ROUTE_RO_GH + ROUTE_GH_EC[1:]


def sh_s19_message(c, ctx, t):
    cam = map_cam_lerp((-25, 18, 1.05), (-20, 20, 1.15), eramp(t, 0, 12))
    MAP.draw(c, cam, highlight=(("ROU", "#e0a030", 0.9), ("GHA", "#e0a030", 0.9), ("ECU", "#e0c030", 0.9),
                                ("BEL", "#e0a030", 0.9)), equator=0.4, t=ctx.T)
    f = eramp(ctx.T, ctx.at(110) - 0.2, 6.0)
    # three legs drawn one after another: plane RO→GH→EC, ship EC→BE, home BE→RO
    legs = [(ALL_ROUTE, "#c0392b"), (ROUTE_SHIP, "#2f4c7e"), (ROUTE_BE_RO, "#c0392b")]
    for j, (pts, col) in enumerate(legs):
        fj = clamp01(f * 3 - j)
        if fj > 0:
            MAP.route(c, pts, cam, fj, color=col)
    for name, (lon, lat), col in (("România", (26.1, 44.43), "#c0392b"), ("Ghana", (-0.19, 5.6), "#2f8a4a"),
                                  ("Ecuador", (-78.47, -0.18), "#c0392b"), ("Belgia", (4.35, 50.85), "#2f4c7e")):
        x, y = map_pt(lon, lat, cam)
        pin(c, x, y, 1.0, col=col)
    # the people we met: small portraits along the bottom
    kp = ctx.ap(110, "oameni", 0.6)
    if kp > 0:
        # each friend stands under their part of the map: Ecuador left, Ghana middle, Belgium right
        for j, (name, fx) in enumerate((("Sofia", 340), ("Pedro", 860), ("Kofi", 1160), ("Marie", 1520))):
            fig, sc = FIG[name]
            p = act(ctx, name, base=dict(armR=(150, 40), handR="wave", smile=1.0), talk=0.0)
            p["mouth"] = "X"
            fig.draw(c, fx, 1060 + (1 - ease(clamp01(kp * 1.5 - j * 0.15))) * 400, sc * 1.6, p)
    words = [("natură", "natură", "#3f8a4a"), ("muncă", "muncă", "#c0532a"), ("pricepere", "pricepere", "#2f6fb8"),
             ("prietenie", "prietenie", "#d8462a")]
    kk = ctx.ap(110, "Acum", 0.6)
    if kk > 0:
        c.drawRect(skia.Rect(0, 0, W, H), fill("#fbf3df", int(200 * min(1, kk))))
        draw_text(c, "Fiecare bucățică de ciocolată", W / 2, 300, 66, "#5a3320", weight=800, a=int(255 * min(1, kk)))
        draw_text(c, "ascunde o poveste despre:", W / 2, 390, 58, "#5a3320", weight=800, a=int(255 * min(1, kk)))
        for j, (key, txt, col) in enumerate(words):
            occ = 1 if key == "natură" else 0
            k = ctx.ap(110, key, 0.5, occ=occ)
            if k > 0:
                x = 300 + j * 440
                label_pill(c, txt, x, 600, 66, appear=k, bg="#fff8ea", border=col, color=col)
                ic_y = 780
                s = ease_out_back(min(1, k))
                if j == 0:
                    leaf(c, x, ic_y + 60, 140 * s, -90, color="#3f8a4a")
                elif j == 1:
                    from .part1 import hand_icon
                    c.save(); c.translate(x, ic_y); c.scale(s, s); hand_icon(c, 0, 20, 70); c.restore()
                elif j == 2:
                    c.save(); c.translate(x, ic_y); c.scale(s, s)
                    c.drawCircle(0, -10, 50, fill("#ffe27a")); c.drawCircle(0, -10, 50, stroke(LINE, 4))
                    c.drawRect(skia.Rect(-22, 40, 22, 70), fill("#9aa6b0")); c.drawRect(skia.Rect(-22, 40, 22, 70), stroke(LINE, 3))
                    c.restore()
                else:
                    heart(c, x, ic_y, 60 * s)


# =====================================================================================================
# closing card (outro hold): everyone together
# =====================================================================================================
def sh_outro(c, ctx, t):
    choco_bg(c, ctx.T)
    soft_light(c, W / 2, 620, 900, "#ffe8c0", 70)
    draw_text(c, "Călătorie în lumea ciocolatei", W / 2, 170, 84, "#fff1d6", weight=800, shadow="#000000",
              a=int(255 * ramp(t, 0.2, 0.6)))
    cast = [("Kofi", KOFI, 0.92, 360), ("Sofia", SOFIA, 0.9, 680), ("Andrei", A_WIN, 0.95, 960),
            ("Pedro", PEDRO, 0.78, 1250), ("Marie", MARIE4, 0.8, 1560)]
    for j, (name, fig, sc, x) in enumerate(cast):
        k = ease_out_back(clamp01((t - 0.4 - j * 0.2) / 0.6))
        if k <= 0:
            continue
        p = act(ctx, name, base=dict(armR=(150, 40), handR="wave", smile=1.0, brows=0.5,
                                     turn=0.25 if x < 960 else (-0.25 if x > 960 else 0.0)), talk=0.0)
        p["mouth"] = "X"
        fig.draw(c, x, 1060 + (1 - k) * 300, sc, p)
        draw_text(c, name, x, 1060 - (560 if name not in ("Pedro", "Marie") else 800) * sc, 40, "#fff1d6", weight=800,
                  a=int(255 * clamp01(k)))
    k = ramp(t, 2.0, 0.6)
    label_pill(c, "Sfârșit", W / 2, 300, 60, appear=k, bg="#ffe7c4")
    fo = ramp(t, (ctx.hold_range("outro")[1] - ctx.hold_range("outro")[0]) - 1.2, 1.2)
    if fo > 0:
        c.drawRect(skia.Rect(0, 0, W, H), fill("#000000", int(255 * fo)))


# =====================================================================================================
def build():
    from .director import Ctx
    c0 = Ctx(0)
    a = c0.at
    S = []
    h0, h1 = c0.hold_range("map_home")
    S.append(Shot(h1, a(101, "jurnalul") - 0.3, sh_s19_home, "s19 home", fade_in=0.5))
    S.append(Shot(a(101, "jurnalul") - 0.3, a(102) - 0.3, sh_s19_journal, "s19 journal", fade_in=0.5))
    S.append(Shot(a(102) - 0.3, a(103) - 0.3, sh_s19_recap, "s19 recap", fade_in=0.5))
    S.append(Shot(a(103) - 0.3, a(104) - 0.3, sh_s19_turn, "s19 turn", fade_in=0.5))
    starts = [a(104) - 0.3, a(105) - 0.3, a(106) - 0.3, c0.hold_range("q3")[1] - 0.6, a(108) - 0.3, a(109) - 0.3]
    for i in range(5):
        S.append(Shot(starts[i], starts[i + 1], make_q(i), f"s19 q{i + 1}", fade_in=0.5))
    o0, o1 = c0.hold_range("outro")
    S.append(Shot(a(109) - 0.3, a(110) - 0.3, sh_s19_share, "s19 share", fade_in=0.5))
    S.append(Shot(a(110) - 0.3, o0, sh_s19_message, "s19 message", fade_in=0.5))
    S.append(Shot(o0, o1, sh_outro, "outro", fade_in=0.8))
    return S
