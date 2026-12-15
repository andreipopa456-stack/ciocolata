"""Arm-mechanics check sheet: every main character in the arm poses used in the film, front and 3/4 views.

usage: python tools/arm_sheet.py [--out output/design/arms] [--tag after]
Writes one PNG per character plus a combined overview (all small enough for git).
"""
import os, sys, argparse
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import skia
from film.gfx import surface, save, draw_text, fill, stroke, C, ROOT
from film.puppet import Pose, arms
from film.characters import Andrei, Kofi, Sofia, Pedro, Marie
from film.props import chocolate_bar

# (label, pose kwargs, prop held at hand_pos: None | "R" | "LR")
POSES = [
    ("neutru", arms("jos", "jos"), None),
    ("salut", arms(R="salut"), None),
    ("arată lateral", arms(R="arată"), None),
    ("arată în sus", arms(R="arată_sus"), None),
    ("mâini pe șold", arms("șold", "șold"), None),
    ("explică", arms(R="explică"), None),
    ("ține în față", arms(R="ține"), "R"),
    ("ține cu ambele", arms("ține2", "ține2"), "LR"),
    ("brațe ridicate", arms("sus", "sus"), None),
    ("gândește", arms(L="gândește", expr="think"), None),
    ("mâna pe cap", arms(R="pe_cap"), None),
    ("umbrește ochii", arms(R="soare"), None),
]
VIEWS = [("față", 0.0), ("3/4 dreapta", 0.5), ("3/4 stânga", -0.5)]


def cast():
    m = Marie(); m.gloved = True
    return [("Andrei (călătorie)", Andrei("B"), 0.40), ("Andrei (iarnă)", Andrei("A"), 0.40),
            ("Andrei (fabrică)", Andrei("F"), 0.40), ("Kofi", Kofi(), 0.40), ("Kofi (uniformă)", Kofi("school"), 0.40),
            ("Sofia", Sofia(), 0.40), ("Bunicul Pedro", Pedro(), 0.30), ("Doamna Marie", m, 0.30)]


def sheet(name, ch, sc, path):
    cw, rh, top, left = 168, 330, 96, 150
    w, h = left + cw * len(POSES) + 20, top + rh * len(VIEWS) + 10
    s = surface(w, h)
    c = s.getCanvas()
    c.clear(C("#f6efe2"))
    draw_text(c, name, 24, 50, 44, "#5a3320", weight=800, align="left")
    for j, (lab, _, _) in enumerate(POSES):
        draw_text(c, lab, left + cw * j + cw / 2, top - 8, 21, "#5a3320", weight=700)
    for i, (vlab, turn) in enumerate(VIEWS):
        y = top + rh * (i + 1) - 30
        draw_text(c, vlab, 16, y - rh / 2 + 20, 24, "#2f4c7e", weight=800, align="left")
        c.drawLine(left - 10, y + 2, w - 10, y + 2, stroke("#d8c8a8", 2))
        for j, (lab, kw, prop) in enumerate(POSES):
            x = left + cw * j + cw / 2
            p = Pose(turn=turn, smile=0.6, **kw)
            ch.draw(c, x, y, sc, p)
            for side in (prop or ""):
                hx, hy = ch.hand_pos(x, y, sc, p, side)
                chocolate_bar(c, hx, hy - 3, 46, 22, kind="milk", angle=-10 if side == "R" else 10)
    save(s, path)
    return s


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(ROOT, "output", "design", "arms"))
    ap.add_argument("--tag", default="after")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    imgs = []
    for k, (name, ch, sc) in enumerate(cast()):
        p = os.path.join(a.out, f"arms_{a.tag}_{k}_{type(ch).__name__.lower()}.png")
        imgs.append(sheet(name, ch, sc, p).makeImageSnapshot())
        print(p)
    # overview: all sheets stacked, half size
    W_ = max(i.width() for i in imgs) // 2
    H_ = sum(i.height() for i in imgs) // 2
    s = surface(W_, H_)
    c = s.getCanvas()
    y = 0
    for im in imgs:
        c.drawImageRect(im, skia.Rect(0, y, im.width() / 2, y + im.height() / 2),
                        skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear))
        y += im.height() / 2
    p = os.path.join(a.out, f"arms_{a.tag}_overview.png")
    save(s, p)
    print(p)


if __name__ == "__main__":
    main()
