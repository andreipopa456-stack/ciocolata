"""YouTube thumbnail (1920x1080 master, scaled to 1280x720 by ffmpeg): plantation, real-looking cocoa tree,
opened pod, Andrei with a chocolate bar, Kofi and Sofia, big title. usage: python tools/thumbnail.py out.png"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import skia
from film.gfx import surface, save, draw_text, fill, stroke, blurred, rrect, vignette, C
from film.envs import plantation
from film.props import cocoa_tree, cocoa_pod_open, chocolate_bar, cocoa_bean
from film.puppet import Pose, arms
from film.characters import Andrei, Kofi, Sofia

S = float(sys.argv[2]) if len(sys.argv) > 2 else 1.35


def main(out):
    s = surface(1920, 1080)
    c = s.getCanvas()
    plantation(c, 0.0)
    cocoa_tree(c, 300, 1110, 1150, seed=21, pods=[("yellow", 0.16, 1), ("orange", 0.28, -1), ("red", 0.24, 1),
                                                   ("green", 0.34, 1)], flowers=True)
    # warm light from the right so the title area pops
    c.drawRect(skia.Rect(0, 0, 1920, 1080), fill("#000000", 30))
    # characters
    ys = 1330
    Sofia().draw(c, 900, ys, S * 0.95, Pose(turn=0.35, smile=1.0, **arms(R="salut")))
    Kofi().draw(c, 1640, ys, S * 0.95, Pose(turn=-0.35, smile=1.0, **arms(L="salut")))
    a = Andrei("B")
    p = Pose(turn=0.0, smile=1.0, **arms("ține2", "ține2"))
    a.draw(c, 1240, ys + 20, S, p)
    hx1, hy1 = a.hand_pos(1240, ys + 20, S, p, "L")
    hx2, hy2 = a.hand_pos(1240, ys + 20, S, p, "R")
    chocolate_bar(c, (hx1 + hx2) / 2, (hy1 + hy2) / 2 - 10, 230, 110, kind="milk", angle=-6)
    # opened pod, front left
    c.drawOval(skia.Rect(470, 1000, 790, 1045), blurred("#1a0d06", 14, 120))
    cocoa_pod_open(c, 630, 900, 240, color="yellow", n_beans=9, lw=3)
    # title
    for txt, y, size, col in (("De unde vine", 150, 112, "#fff6e0"), ("CIOCOLATA?", 290, 168, "#ffcf4a")):
        draw_text(c, txt, 1240, y, size, col, weight=800, outline="#3a1d0e", ow=26, shadow="#000000")
    # badge
    c.drawPath(rrect(1450, 330, 400, 76, 38), fill("#c0392b"))
    c.drawPath(rrect(1450, 330, 400, 76, 38), stroke("#fff6e0", 5))
    draw_text(c, "FILM EDUCATIV", 1650, 384, 44, "#ffffff", weight=800)
    vignette(c, strength=90)
    save(s, out)


if __name__ == "__main__":
    main(sys.argv[1])
