"""One key frame per place -> output/design/kf_*.png"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import skia
from film.gfx import *
from film.characters import Andrei, Kofi, Sofia, Pedro, Marie
from film.puppet import Pose
from film.envs import *
from film.world import label_pill, passport_stamp, progress_bar, arrow, step_badge
from film.props import chocolate_bar, cocoa_pod, cocoa_pod_open

OUT = os.path.join(ROOT, "output", "design")


def finish(s, name):
    c = s.getCanvas()
    vignette(c, strength=90)
    apply_grain(c)
    save(s, os.path.join(OUT, name))
    print(name)


def kf_romania():
    s = surface(); c = s.getCanvas()
    cam = {"x": -40, "zoom": 1.32}
    romania_room(c, t=2.0, cam=cam)
    A = Andrei("A")
    pose = Pose(turn=0.3, armR=(14, 118), armL=(8, 35), handR="hold", look=(0.45, 0.35), brows=0.5, mouth="X",
                smile=0.9, head_tilt=5)
    layer(c, cam, 1.0)
    X, Y, SC = 1010, 1040, 1.05
    A.draw(c, X, Y, SC, pose)
    hx, hy = A.hand_pos(X, Y, SC, pose, "R")
    chocolate_bar(c, hx + 22, hy - 4, 128, 58, kind="milk", angle=-14)
    c.restore()
    romania_desk(c, t=2.0, cam=cam, globe_lon=15, globe_equator=0.0)
    label_pill(c, "tabletă de ciocolată", 1500, 520, 44, pointer=to_screen(cam, 1.0, hx + 50, hy - 20))
    finish(s, "kf_1_romania.png")


def kf_ghana():
    s = surface(); c = s.getCanvas()
    ghana_street(c, t=1.0)
    crowd(c, 1.0, {}, n=8, seed=3, y=885, scale=0.62)
    K, A = Kofi("casual"), Andrei("B")
    K.draw(c, 760, 1030, 1.15, Pose(turn=0.4, armR=(150, -10), handR="wave", mouth="D", smile=1.0, brows=0.5))
    A.draw(c, 1180, 1030, 1.15, Pose(turn=-0.4, armL=(14, 100), handL="hold", mouth="X", smile=0.9, brows=0.6,
                                     look=(-0.4, 0)))
    label_pill(c, "Akwaaba! = Bun venit!", 760, 300, 46, bg="#fff3d0")
    label_pill(c, "Accra", 300, 470, 46)
    passport_stamp(c, "Ghana", 250, 200, 220, rot=-12, color="#2f7a3a")
    finish(s, "kf_2_ghana.png")


def kf_ecuador():
    s = surface(); c = s.getCanvas()
    ecuador_andes(c, t=1.0)
    S_, A = Sofia("sneakers"), Andrei("B")
    S_.draw(c, 640, 1040, 1.15, Pose(turn=0.45, armR=(115, 25), handR="point", mouth="C", smile=0.9, brows=0.6,
                                     look=(0.6, -0.6), head_tilt=-4))
    A.draw(c, 1000, 1040, 1.15, Pose(turn=0.2, mouth="E", smile=0.3, brows=1.0, look=(0.3, -0.35)))
    hummingbird(c, 1460, 760, 0.9, 0.37)
    label_pill(c, "Chimborazo", 840, 180, 44, pointer=(860, 270))
    label_pill(c, "Quito", 1320, 560, 42, pointer=(1180, 650))
    passport_stamp(c, "Ecuador", 1700, 210, 220, rot=10, color="#b0302a")
    finish(s, "kf_3_ecuador.png")


def kf_plantation():
    s = surface(); c = s.getCanvas()
    plantation(c, t=1.0)
    plantation_fg_tree(c, x=470, h=900)
    P_, S_, A = Pedro(), Sofia("boots"), Andrei("B")
    A.draw(c, 870, 1040, 1.1, Pose(turn=-0.35, mouth="X", smile=0.6, brows=0.9, look=(-0.6, -0.3)))
    S_.draw(c, 1130, 1050, 1.1, Pose(turn=-0.3, armL=(100, 30), handL="point", mouth="X", smile=0.8, look=(-0.6, -0.2)))
    P_.draw(c, 1460, 1060, 1.0, Pose(turn=-0.4, armL=(70, 40), handL="open", mouth="C", smile=0.8, look=(-0.5, 0)))
    label_pill(c, "fruct de cacao (păstaie)", 820, 470, 40, pointer=(522, 745))
    label_pill(c, "flori pe trunchi", 230, 600, 36, pointer=(432, 676))
    progress_bar(c, 0, x=330, y=36, w=1260)
    finish(s, "kf_4_plantation.png")


def kf_factory():
    s = surface(); c = s.getCanvas()
    factory(c, t=1.0)
    roaster(c, 430, 640, 1.1, 1.0)
    melanger(c, 1560, 640, 0.95, 1.0)
    M = Marie(); M.gloved = True
    A = Andrei("F")
    M.draw(c, 900, 1050, 1.0, Pose(turn=-0.3, armR=(40, 70), handR="open", armL=(60, 20), handL="open", mouth="C",
                                   smile=0.8, look=(-0.4, 0)))
    A.draw(c, 1180, 1050, 1.08, Pose(turn=-0.35, mouth="D", smile=0.9, brows=0.9, look=(-0.7, -0.2)))
    conveyor(c, -50, 1000, 2100, 1.0, items="bars")
    label_pill(c, "prăjirea boabelor", 430, 330, 42, pointer=(430, 520))
    progress_bar(c, 5, x=330, y=36, w=1260)
    passport_stamp(c, "Belgia", 1760, 230, 200, rot=-8, color="#6b3a1e")
    finish(s, "kf_5_factory.png")


if __name__ == "__main__":
    which = sys.argv[1:] or ["romania", "ghana", "ecuador", "plantation", "factory"]
    for w in which:
        globals()["kf_" + w]()
