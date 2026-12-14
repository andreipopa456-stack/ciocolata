"""Character sheets: turnaround + expressions + mouth shapes -> output/design/"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import skia
from film.gfx import *
from film.characters import Andrei, Kofi, Sofia, Pedro, Marie
from film.puppet import Pose

OUT = os.path.join(ROOT, "output", "design")
os.makedirs(OUT, exist_ok=True)

INFO = {
    "Andrei": ("ANDREI", "8 ani, România · personajul principal",
               ["#f6cfb0", "#6e3d1f", "#8a5a2b", "#a9dc8e", "#d8c49b", "#d9a521", "#d63a2f", "#22386e", "#2f4c7e"]),
    "Kofi": ("KOFI", "8 ani, Ghana · prietenul din Accra",
             ["#7a4a30", "#1b1210", "#f28b2c", "#f6f1e6", "#26335e", "#2f6fc4", "#e9c227", "#6b4426"]),
    "Sofia": ("SOFIA", "8–9 ani, Ecuador · nepoata bunicului Pedro",
              ["#d9a27a", "#3d2214", "#f7cf2e", "#86b4dc", "#3f9a4a", "#d8322a"]),
    "Pedro": ("BUNICUL PEDRO", "~65 de ani, Ecuador · cultivator de cacao",
              ["#c58a62", "#a8a6a2", "#e6cf94", "#2c2420", "#a9c8e6", "#7a5434", "#232323"]),
    "Marie": ("DOAMNA MARIE", "~40 de ani, Belgia · specialistă în ciocolată",
              ["#f6d8c4", "#a8471f", "#4f8a4a", "#fbfbf8", "#9fd0ee", "#3d4a63", "#6b3a1e"]),
}

PAPER = "#f3ead9"


def sheet_bg(c, title, sub):
    c.clear(C(PAPER))
    c.drawRect(skia.Rect(0, 0, W, 96), fill("#5a3320"))
    c.drawRect(skia.Rect(0, 96, W, 102), fill("#c8873f"))
    draw_text(c, title, 48, 66, 54, "#fff3dc", align="left", weight=800)
    draw_text(c, sub, W - 48, 62, 30, "#f1d3a6", align="right", name="Nunito", weight=700)


def label(c, s, x, y, size=26):
    draw_text(c, s, x, y, size, "#5a3320", name="Nunito", weight=800)


def swatches(c, cols, x, y):
    for i, col in enumerate(cols):
        c.drawRoundRect(skia.Rect(x + i * 52, y, x + i * 52 + 44, y + 44), 10, 10, fill(col))
        c.drawRoundRect(skia.Rect(x + i * 52, y, x + i * 52 + 44, y + 44), 10, 10, stroke("#5a3320", 2))


def head_cy(ch):
    return ch.skeleton(Pose())["head_cy"]


def turnaround(name, variants):
    title, sub, cols = INFO[name]
    s = surface()
    c = s.getCanvas()
    sheet_bg(c, title + " – turnaround", sub)
    n = sum(len(v[1]) for v in variants)
    xs = [W * (i + 0.5) / n for i in range(n)]
    i = 0
    for ch, views in variants:
        sc = 1.25 if not ch.adult else 1.0
        for lab, turn in views:
            pose = Pose(turn=turn, armL=(10, 8), armR=(10, 8), smile=0.45)
            ch.draw(c, xs[i], 960, sc, pose)
            label(c, lab, xs[i], 1035)
            i += 1
    if len(variants) > 1:  # separator between outfits
        k = len(variants[0][1])
        x = W * k / n
        c.drawLine(x, 130, x, 990, stroke("#c8a47a", 3))
        for (ch, views), x0, x1 in ((variants[0], 0, x), (variants[1], x, W)):
            draw_text(c, ch_outfit_label(ch), (x0 + x1) / 2 + (40 if x0 == 0 else 0), 205, 27 if x1 - x0 < 900 else 30, "#8a4b22", name="Nunito", weight=800)
    swatches(c, cols, 48, 118)
    path = os.path.join(OUT, f"char_{name.lower()}_1_turnaround.png")
    save(s, path)
    return path


def ch_outfit_label(ch):
    o = getattr(ch, "outfit", None)
    return {"A": "Ținuta A – iarna, în România (scenele 1, 2, 19)",
            "B": "Ținuta B – în călătorie (scenele 3–18)",
            "casual": "Acasă și în oraș", "school": "Uniforma de școală"}.get(o, "")


def head_panel(c, ch, pose, x, y, sc, cap):
    r = 118
    c.save()
    c.clipRRect(skia.RRect.MakeRectXY(skia.Rect(x - r, y - r, x + r, y + r), 26, 26), doAntiAlias=True)
    c.drawPaint(fill("#fbf5ea"))
    ch.draw(c, x, y - head_cy(ch) * sc + 6 * sc, sc, pose)
    c.restore()
    c.drawRoundRect(skia.Rect(x - r, y - r, x + r, y + r), 26, 26, stroke("#c8a47a", 3))
    label(c, cap, x, y + r + 34, 24)


EXPR = {
    "neutru": dict(smile=0.35),
    "bucurie": dict(smile=1.0, mouth="D", brows=0.4),
    "uimire": dict(smile=0.2, mouth="E", brows=1.0, look=(0, -0.5)),
    "gânditor": dict(smile=0.0, expr="think", brows=0.3, brow_tilt=0.5, look=(-0.6, -0.7), head_tilt=-6),
    "surpriză": dict(smile=0.0, mouth="D", brows=1.3),
    "râde": dict(smile=1.0, mouth="D", expr="laugh", brows=0.5, head_tilt=4),
}
SPECIAL = {
    "Andrei": ("„Amar!”", dict(expr="bitter", brows=-0.6, brow_tilt=1.0, blink=0.35, smile=-0.5, mouth="X")),
    "Kofi": ("mândru", dict(smile=0.9, mouth="C", brows=0.5, head_tilt=-5, look=(0.3, 0))),
    "Sofia": ("„Știai că…?”", dict(smile=0.8, mouth="X", brows=0.8, brow_tilt=-0.6, head_tilt=8, look=(0.4, 0))),
    "Pedro": ("„Ha-ha!”", dict(smile=1.0, mouth="D", expr="laugh", head_tilt=-6)),
    "Marie": ("cu ochiul", dict(smile=0.9, expr="wink", mouth="X", head_tilt=5)),
}
VIS = [("X", "repaus"), ("A", "M B P"), ("B", "consoane"), ("C", "E"), ("D", "A"), ("E", "O"), ("F", "U"),
       ("G", "F V"), ("H", "L")]


def expressions(name, ch):
    title, sub, cols = INFO[name]
    s = surface()
    c = s.getCanvas()
    sheet_bg(c, title + " – expresii și guri", sub)
    sc = 1.75 if not ch.adult else 1.75
    exprs = list(EXPR.items()) + [SPECIAL[name]]
    for i, (cap, kw) in enumerate(exprs):
        head_panel(c, ch, Pose(turn=0.25, **kw), 150 + i * 270, 270, sc, cap)
    # mouth shapes for lip-sync
    draw_text(c, "Forme de gură pentru lip-sync (se mișcă doar gura personajului care vorbește)", W / 2, 560, 30,
              "#8a4b22", name="Nunito", weight=800)
    for i, (v, cap) in enumerate(VIS):
        x = 115 + i * 211
        r = 92
        y = 700
        c.save()
        c.clipRRect(skia.RRect.MakeRectXY(skia.Rect(x - r, y - r * 0.75, x + r, y + r * 0.75), 20, 20), doAntiAlias=True)
        c.drawPaint(fill("#fbf5ea"))
        sc2 = 3.4
        cy = head_cy(ch)
        ch.draw(c, x, y - (cy + 38 + (4 if ch.adult else 0)) * sc2, sc2, Pose(turn=0.0, mouth=v, smile=0.3))
        c.restore()
        c.drawRoundRect(skia.Rect(x - r, y - r * 0.75, x + r, y + r * 0.75), 20, 20, stroke("#c8a47a", 3))
        draw_text(c, v, x, y + r * 0.75 + 40, 34, "#5a3320", weight=800)
        draw_text(c, cap, x, y + r * 0.75 + 72, 22, "#8a6a50", name="Nunito", weight=700)
    # notes / consistency
    notes = {
        "Andrei": "Smoc rebel în vârf · pistrui pe nas · ochi căprui-alune · rucsac galben-muștar cu steagul României",
        "Kofi": "Puțin mai înalt decât Andrei · păr scurt negru · zâmbet mare · kente doar ca țesătură arătată, nu ca haină",
        "Sofia": "O singură coadă împletită groasă · agrafă roșie · tricou galben · salopetă scurtă din denim deschis",
        "Pedro": "Pălărie de paie toquilla cu bandă închisă · mustață scurtă gri · cămașă albastră cu mânecile suflecate",
        "Marie": "Bob scurt arămiu · ochelari rotunzi cu ramă închisă · ochi verzi · halat alb, bonetă, mănuși albastre",
    }[name]
    c.drawRoundRect(skia.Rect(60, 900, W - 60, 1040), 24, 24, fill("#fbf5ea"))
    draw_text(c, "De verificat în fiecare scenă:", 100, 950, 28, "#8a4b22", name="Nunito", weight=800, align="left")
    draw_text(c, notes, 100, 1000, 27, "#5a3320", name="Nunito", weight=600, align="left")
    swatches(c, cols, W - 60 - 52 * len(cols), 922)
    path = os.path.join(OUT, f"char_{name.lower()}_2_expressions.png")
    save(s, path)
    return path


VIEWS = [("față", 0.0), ("trei sferturi", 0.5), ("profil", 1.0), ("spate", 2.0)]
VIEWS2 = [("față", 0.0), ("trei sferturi", -0.5)]

if __name__ == "__main__":
    out = []
    out.append(turnaround("Andrei", [(Andrei("B"), VIEWS), (Andrei("A"), VIEWS2)]))
    out.append(expressions("Andrei", Andrei("B")))
    out.append(turnaround("Kofi", [(Kofi("casual"), VIEWS), (Kofi("school"), VIEWS2)]))
    out.append(expressions("Kofi", Kofi("casual")))
    out.append(turnaround("Sofia", [(Sofia("boots"), VIEWS), (Sofia("sneakers"), [("față, în oraș", 0.0)])]))
    out.append(expressions("Sofia", Sofia()))
    m = Marie()
    out.append(turnaround("Pedro", [(Pedro(), VIEWS)]))
    out.append(expressions("Pedro", Pedro()))
    out.append(turnaround("Marie", [(m, VIEWS)]))
    out.append(expressions("Marie", m))
    print("\n".join(out))
