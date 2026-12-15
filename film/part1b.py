"""PART I – scenes 3 (Ghana) and 4 (Ecuador)."""
import math, random
import numpy as np
import skia
from .gfx import (W, H, C, mix, darker, lighter, catmull, poly, ellipse, rrect, capsule, union, inter, diff, fill,
                  stroke, cel, flat, lin_grad, rad_grad, grad_paint, blurred, LINE, draw_text, ease, ease_out_back,
                  noise_paint, soft_light, lerp, font)
from .director import Ctx, Shot, Track, act
from .characters import Andrei, Kofi, Sofia, Pedro, Extra
from .puppet import Pose
from .envs import (to_screen, layer, sky, ghana_street, crowd, ghana_school, ecuador_andes, hummingbird,
                   plantation, plantation_fg_tree)
from .world import (draw_globe, label_pill, passport_stamp, draw_flag, arrow, ROUTE_GH_EC, CITIES)
from .props import (cocoa_flower, cocoa_pod, cocoa_pod_open, cocoa_tree, cocoa_bean, leaf, fruit, palm_tree, mountain, cloud,
                    house, banana_plant, chocolate_bar)
from .props2 import *
from .common import *
from .part1 import A_TRV, KOFI, KOFI_S, SOFIA, PEDRO, T, eye_icon, equator_on_map

GH_CAM = (2.0, 7.0, 3.2)


# =====================================================================================================
# SCENE 3 – Ghana
# =====================================================================================================
def sh_s3_map(c, ctx, t):
    cam = map_cam_lerp((6, 20, 2.0), (2, 6, 3.4), eramp(t, 0, 3.0))
    MAP.draw(c, cam, highlight=(("GHA", "#e0a030", 1.0),), equator=0.5, t=ctx.T)
    x, y = map_pt(-1.0, 7.9, cam)
    label_pill(c, "Africa", *map_pt(20, 12, cam), 58, appear=ctx.ap(8, "Africa"))
    label_pill(c, "Ghana", x + 40, y - 120, 52, appear=ctx.ap(8, "Ghana"), pointer=(x, y), bg="#fff3c4")
    k = ctx.ap(8, "vestul", 0.6)
    arrow(c, x + 380, y + 120, x + 60, y + 60, color="#c0532a", w=12, progress=k, bend=0.15)
    label_pill(c, "vest", x + 440, y + 150, 44, appear=k)
    label_pill(c, "Oceanul Atlantic", *map_pt(-18, -4, cam), 48, appear=ctx.ap(8, "Oceanului"), bg="#e3f0ff",
               border="#4a7ab0")
    passport_stamp(c, "Ghana", W - 260, H - 230, 230, appear=1.0, color="#2f8a4a", rot=-10)
    scene_title(c, ctx.T - ctx.at(8), "3. Prima destinație: Ghana, Africa")


def sh_s3_flag(c, ctx, t):
    c.drawRect(skia.Rect(0, 0, W, H), grad_paint(lin_grad((0, 0), (0, H), ["#6fb2e0", "#bfe0f0", "#fbe6b0"])))
    soft_light(c, 1650, 150, 600, "#fff3c0", 140)
    cloud(c, 300 + t * 8, 160, 110, a=220)
    draw_flag(c, "GH", 520, 230, 900, t=ctx.T, pole_h=900)
    fx, fy, fw = 520, 230, 900
    fh = fw * 2 / 3
    label_pill(c, "roșu", fx + fw + 160, fy + fh / 6, 50, appear=ctx.ap(8, "roșu"), pointer=(fx + fw - 80, fy + fh / 6))
    label_pill(c, "galben", fx + fw + 180, fy + fh / 2 + 10, 50, appear=ctx.ap(8, "galben"),
               pointer=(fx + fw - 80, fy + fh / 2))
    label_pill(c, "verde", fx + fw + 160, fy + fh * 5 / 6 + 20, 50, appear=ctx.ap(8, "verde"),
               pointer=(fx + fw - 80, fy + fh * 5 / 6))
    label_pill(c, "stea neagră", fx + fw / 2 + 20, fy + fh + 120, 50, appear=ctx.ap(8, "stea"),
               pointer=(fx + fw / 2, fy + fh / 2 + 30))


def two_shot(c, ctx, cam, left, right, ltr=None, rtr=None, lname="Andrei", rname="Kofi", lx=640, rx=1280,
             y=1180, sc=1.35, lbase=None, rbase=None, l_in=1.0, r_in=1.0):
    layer(c, cam, 1.0)
    pl = act(ctx, lname, base=lbase or dict(turn=0.5, look=(0.7, 0), smile=0.8), track=ltr, listen_to=rname)
    pr = act(ctx, rname, base=rbase or dict(turn=-0.5, look=(-0.7, 0), smile=0.8), track=rtr, listen_to=lname)
    if r_in > 0:
        right.draw(c, rx + (1 - r_in) * 900, y, sc * (1.04 if rname == "Kofi" else 1.0), pr)
    if l_in > 0:
        left.draw(c, lx - (1 - l_in) * 900, y, sc, pl)
    c.restore()
    return pl, pr


def sh_s3_street(c, ctx, t):
    """Ce cald! -> Kofi arrives: Akwaaba! -> Andrei introduces himself -> Kofi starts telling."""
    cam = cam_lerp({"x": -80, "zoom": 1.25, "y": -40}, {"x": 40, "zoom": 1.32, "y": -40}, ramp(t, 0, 25))
    ghana_street(c, t=ctx.T, cam=cam)
    crowd(c, ctx.T, cam, n=8, seed=4, y=880, scale=0.62, depth=0.8, region=(-200, 2200))
    kin = eramp(ctx.T, ctx.at(9) - 1.2, 1.1)
    walk = 1 - kin
    ltr = Track([(ctx.at(8, "Ce") - 0.1, dict(turn=0.1, armR=(30, 150), handR="open", smile=0.6, brows=0.6,
                                              look=(0, -0.6))),
                 (ctx.at(8, "soare"), dict(armR=(150, 130), handR="open", look=(0.3, -0.9))),
                 (ctx.at(9) - 0.5, dict(turn=0.5, armR=(8, 12), look=(0.7, 0), brows=0.9, smile=0.9)),
                 (ctx.at(10), dict(armR=(150, 40), handR="wave", smile=1.0)),
                 (ctx.at(10, "Eu") + 0.2, dict(armR=(40, 120), handR="open")),
                 (ctx.at(10, "Am"), dict(armR=(70, 70), handR="open"))])
    rtr = Track([(ctx.at(9) - 1.2, dict(turn=-0.7, stride=0.0)),
                 (ctx.at(9), dict(turn=-0.5, armR=(150, 40), handR="wave", smile=1.0, brows=0.8)),
                 (ctx.at(9, "Asta"), dict(armR=(8, 12), armL=(60, 90), handL="open")),
                 (ctx.at(9, "Eu"), dict(armL=(30, 130), handL="open", armR=(8, 12))),
                 (ctx.at(9, "Bine"), dict(armL=(100, 30), handL="open", armR=(100, 30), handR="open", smile=1.0)),
                 (ctx.at(10), dict(armL=(8, 12), armR=(8, 12))),
                 (ctx.at(11), dict(armR=(70, 60), handR="point", smile=1.0))])
    stride = math.sin(ctx.T * 9) * walk
    pl, pr = two_shot(c, ctx, cam, A_TRV, KOFI, ltr, rtr, lx=760, rx=1220, y=1080, sc=1.25,
                      rbase=dict(turn=-0.6, stride=stride, bob=-abs(math.cos(ctx.T * 9)) * 6 * walk),
                      r_in=kin if ctx.T < ctx.at(9) + 1 else 1.0)
    # heat + sun
    hk = ctx.ap(8, "cald", 0.5) * (1 - ctx.ap(9, None, 0.6))
    if hk > 0:
        soft_light(c, 1600, 120, 1000, "#ffd060", int(110 * hk))
        if card(c, 300, 230, 220, 220, appear=hk):
            icon_thermo(c, 0, 0, 80, 0.95)
            c.restore()
        if card(c, 560, 200, 220, 220, appear=ctx.ap(8, "soare", 0.4) * (1 - ctx.ap(9, None, 0.6))):
            icon_sun(c, 0, 0, 50, ctx.T)
            c.restore()
    label_pill(c, "Akwaaba! = Bun venit!", 1200, 170, 58, appear=ctx.ap(9, "Akwaaba") * (1 - ctx.ap(10, None, 0.5)),
               bg="#fff3c4")
    label_pill(c, "limba twi", 1200, 290, 44, appear=ctx.ap(9, "twi") * (1 - ctx.ap(10, None, 0.5)))
    label_pill(c, "Kofi, 8 ani", 1560, 420, 46, appear=ctx.ap(9, "Kofi") * (1 - ctx.ap(10, None, 0.5)),
               bg="#ffe7c4")
    label_pill(c, "Andrei, din România", 520, 420, 44, appear=ctx.ap(10, "Andrei") * (1 - ctx.ap(11, None, 0.5)))


def sh_s3_farmers(c, ctx, t):
    """Mulți fermieri din Ghana cultivă cacao."""
    cam = {"x": -100 + t * 16, "zoom": 1.1}
    plantation(c, t=ctx.T, cam=cam, rays=1.0)
    layer(c, cam, 0.9)
    for i, (x, pose) in enumerate(((860, dict(turn=0.4, armR=(150, 60), handR="hold", look=(0.6, -0.8))),
                                   (1240, dict(turn=-0.3, armL=(20, 110), handL="hold", armR=(20, 110), handR="hold")))):
        e = Extra(seed=31 + i, adult=True, palette="ghana", outfit=(("#3fa86a", "#6b4426"), ("#e8b84a", "#26335e"))[i])
        p = act(ctx, f"farmer{i}", base=pose)
        e.draw(c, x, 1010, 0.9, p)
        if i == 1:
            hx, hy = e.hand_pos(x, 1010, 0.9, p, "R")
            c.drawPath(rrect(hx - 90, hy - 30, 180, 80, 24), fill("#a8743a"))
            for k in range(5):
                cocoa_pod(c, hx - 60 + k * 30, hy - 30, 60, angle=-60 + k * 20, color=("yellow", "orange")[k % 2],
                          lw=2, stalk=False)
            c.drawPath(rrect(hx - 90, hy - 30, 180, 80, 24), stroke(LINE, 3))
    c.restore()
    plantation_fg_tree(c, t=ctx.T, cam=cam, x=420, h=900)
    label_pill(c, "fermieri din Ghana", W / 2, 140, 54, appear=ctx.ap(11, "fermieri"))
    label_pill(c, "cacao", 600, 520, 46, appear=ctx.ap(11, "cacao"), pointer=(430, 700))


def sh_s3_tetteh(c, ctx, t):
    """storybook memory: Tetteh Quarshie brings cocoa seeds (1879), cocoa spreads."""
    paper_bg(c, "#f2e2c2", "#dcc39a")
    # sepia storybook frame
    c.save()
    r = skia.RRect.MakeRectXY(skia.Rect(140, 110, W - 140, H - 110), 40, 40)
    c.clipRRect(r, doAntiAlias=True)
    c.drawRect(skia.Rect(0, 0, W, H), grad_paint(lin_grad((0, 110), (0, H), ["#f4dcae", "#e0b878", "#b88a52"])))
    # distant sea with a small sailing boat (he brought the seeds from across the sea)
    c.drawRect(skia.Rect(0, 640, W, 720), fill("#9fae9a"))
    for k in range(10):
        c.drawLine(180 + k * 170, 670 + (k % 3) * 14, 240 + k * 170, 670 + (k % 3) * 14, stroke("#7e8f7a", 3))
    sailing_ship(c, 700 - (ctx.T * 6) % 200, 650, 0.35, ctx.T, facing=-1)
    for k in range(4):
        hx0 = 100 + k * 520
        c.drawPath(ellipse(hx0, 760, 420, 110), fill(("#c49a5e", "#b88c52")[k % 2]))
    grow = eramp(ctx.T, ctx.at(11, "De"), 3.5)
    for k in range(7):
        h = (180 + (k % 3) * 60) * grow
        if h > 10:
            cocoa_tree(c, 300 + k * 230, 880, h, seed=k + 2, detail=0.5, flowers=False)
    c.drawRect(skia.Rect(0, 870, W, H), fill("#a8743a"))
    sx = 1250 - 260 * eramp(ctx.T, ctx.at(11, "fermier"), 3.0)
    e = Extra(seed=7, adult=True, palette="ghana", outfit=("#f4efe6", "#6b4426"))
    e.dress, e.long_hair = False, False
    p = act(ctx, "tetteh", base=dict(turn=-0.45, look=(-0.4, 0), armR=(40, 100), handR="hold", stride=math.sin(ctx.T * 6) * 0.5 *
                                     (1 - eramp(ctx.T, ctx.at(11, "semințe"), 0.4)), smile=0.6))
    e.draw(c, sx, 990, 1.0, p)
    hx, hy = e.hand_pos(sx, 990, 1.0, p, "R")
    for k in range(5):
        cocoa_bean(c, hx - 36 + k * 15, hy - 10 - (k % 2) * 10, 15, stage="fresh", angle=k * 30)
    c.drawPaint(noise_paint(0.01, 3, 2, 0.18, blend=skia.BlendMode.kMultiply))
    c.drawRect(skia.Rect(0, 0, W, H), fill("#c89a5a", 60))
    c.restore()
    c.drawRRect(r, stroke("#8a5a30", 10))
    label_pill(c, "acum aproape 150 de ani", W / 2, 200, 56, appear=ctx.ap(11, "acum"), bg="#fff3c4")
    label_pill(c, "1879", W / 2 + 470, 200, 46, appear=ctx.ap(11, "ani", 0.4))
    label_pill(c, "Tetteh Quarshie", sx - 420, 380, 54, appear=ctx.ap(11, "Tetteh"), pointer=(sx - 60, 420))
    label_pill(c, "semințe de cacao", hx - 300, hy + 160, 44, appear=ctx.ap(11, "semințe"), pointer=(hx, hy))


def kofi_andrei_market(c, ctx, t, ltr=None, rtr=None, cards=None, zoom=1.35, xoff=0):
    cam = {"x": xoff + 20 * math.sin(t * 0.2), "zoom": zoom, "y": -60}
    ghana_street(c, t=ctx.T, cam=cam, flag=False)
    crowd(c, ctx.T, cam, n=6, seed=9, y=870, scale=0.6, depth=0.8, region=(-200, 2200))
    return two_shot(c, ctx, cam, A_TRV, KOFI, ltr, rtr, lx=720, rx=1220, y=1080, sc=1.3)


def sh_s3_weather(c, ctx, t):
    ltr = Track([(ctx.at(12), dict(turn=0.5, armR=(60, 80), handR="open", brows=0.7, look=(0.7, 0))),
                 (ctx.at(13), dict(armR=(8, 12), brows=0.2))])
    rtr = Track([(ctx.at(13), dict(armR=(60, 100), handR="open", turn=-0.4)),
                 (ctx.at(13, "Avem"), dict(armR=(110, 40), handR="open", armL=(30, 60))),
                 (ctx.at(13, "secetoase"), dict(armL=(8, 12)))])
    kofi_andrei_market(c, ctx, t, ltr, rtr)
    icons = [(13, "cald", "sun", "cald tot anul", 330), (13, "ninge", "snow", "nu ninge", 650),
             (13, "ploi", "rain", "ploi mari", 1270), (13, "secetoase", "dry", "secetă", 1590)]
    for ln, key, kind, lab, x in icons:
        k = ctx.ap(ln, key, 0.45)
        if k > 0 and card(c, x, 220, 270, 270, appear=k):
            if kind == "sun":
                icon_sun(c, 0, -20, 52, ctx.T)
            elif kind == "snow":
                icon_snowflake(c, 0, -20, 60, col="#7fb4f0", rot=ctx.T * 0.3)
                cross_out(c, 0, -20, 66, ramp(ctx.T, ctx.at(13, "niciodată"), 0.5))
            elif kind == "rain":
                icon_rain(c, 0, -40, 80, ctx.T)
            else:
                c.drawRect(skia.Rect(-100, 10, 100, 70), fill("#d8a868"))
                for j in range(5):
                    c.drawPath(poly([(-90 + j * 40, 12), (-80 + j * 40, 40), (-92 + j * 40, 68)], closed=False),
                               stroke("#8a5a30", 3))
                icon_sun(c, 0, -50, 34, ctx.T)
            draw_text(c, lab, 0, 110, 38, "#5a3320", weight=700)
            c.restore()


def sh_s3_accra(c, ctx, t):
    cam = cam_lerp({"x": 60, "zoom": 1.0}, {"x": -60, "zoom": 1.06}, ramp(t, 0, 9))
    ghana_street(c, t=ctx.T, cam=cam)
    layer(c, cam, 0.85)
    for k, (col, sp, y) in enumerate((("#d8462a", 160, 1000), ("#2f6fb8", -130, 1040), ("#f2c21c", 190, 1070))):
        x = (ctx.T * sp + k * 700) % 2600 - 300
        car(c, x, y, 0.9, col=col, facing=1 if sp > 0 else -1)
    c.restore()
    crowd(c, ctx.T, cam, n=11, seed=12, y=900, scale=0.62, depth=0.95, region=(-200, 2200))
    label_pill(c, "Accra – capitala Ghanei", W / 2, 140, 58, appear=ctx.ap(13, "Accra"), bg="#fff3c4")
    label_pill(c, "ocean", 300, 440, 44, appear=ctx.ap(13, "ocean"), pointer=to_screen(cam, 0.2, 250, 600),
               bg="#e3f0ff", border="#4a7ab0")
    label_pill(c, "clădiri înalte", 1240, 300, 44, appear=ctx.ap(13, "clădiri"), pointer=to_screen(cam, 0.2, 1100, 420))
    label_pill(c, "piață", 620, 560, 44, appear=ctx.ap(13, "piețe"), pointer=to_screen(cam, 0.8, 600, 680))
    label_pill(c, "mașini", 1600, 760, 44, appear=ctx.ap(13, "mașini"))


def sh_s3_village(c, ctx, t):
    c.drawRect(skia.Rect(0, 0, W, H), grad_paint(lin_grad((0, 0), (0, H), ["#8fc8e8", "#d8ecd0", "#f0e4b8"])))
    soft_light(c, 1500, 160, 600, "#fff3c0", 120)
    for k in range(14):
        c.drawCircle(-50 + k * 150, 560 - (k % 3) * 30, 150, fill(mix("#3f7a2a", "#d8ecd0", 0.35)))
    c.save(); c.translate(-t * 10, 0)
    village(c, 260, 800, 1.2, seed=6)
    c.restore()
    c.drawRect(skia.Rect(0, 800, W, H), grad_paint(lin_grad((0, 800), (0, H), ["#7aa84a", "#4f7a2a"])))
    for k in range(9):
        y = 860 + k * 26
        c.drawLine(0, y, W, y + 10, stroke("#5f8a3a", 6, 150))
    for i in range(3):
        e = Extra(seed=60 + i, adult=True, palette="ghana")
        x = 500 + i * 420
        e.draw(c, x, 1020, 0.6, act(ctx, f"vil{i}", base=dict(turn=0.3, armR=(70 + 30 * math.sin(ctx.T * 2 + i), 40),
                                                             handR="fist")))
    label_pill(c, "sate și păduri verzi", W / 2, 140, 56, appear=ctx.ap(13, "sate"))
    label_pill(c, "oamenii cultivă pământul", W / 2, 960, 46, appear=ctx.ap(13, "cultivă"))


def sh_s3_fruits(c, ctx, t):
    """fruit stall close-up: mango, papaya, bananas, pineapple -> taste."""
    c.drawRect(skia.Rect(0, 0, W, H), grad_paint(lin_grad((0, 0), (0, H), ["#f2b24a", "#e88a3a", "#b8602a"])))
    soft_light(c, 400, 100, 900, "#fff3c0", 120)
    # awning
    aw = poly([(-50, 0), (W + 50, 0), (W + 50, 150), (-50, 150)])
    c.drawPath(aw, fill("#2f8ac8"))
    for k in range(0, W + 100, 120):
        c.drawRect(skia.Rect(k, 0, k + 60, 150), fill("#f8e8c0"))
    for k in range(0, W + 100, 60):
        c.drawCircle(k + 30, 150, 30, fill("#2f8ac8" if (k // 60) % 2 == 0 else "#f8e8c0"))
    c.drawRect(skia.Rect(0, 700, W, H), fill("#8a5a32"))
    c.drawRect(skia.Rect(0, 690, W, 712), fill("#6b4022"))
    kinds = [("mango", "Mango", 330), ("papaya", "Papaya", 760), ("banana", "Banane", 1180), ("pineapple", "Ananas", 1590)]
    for i, (kind, lab, x) in enumerate(kinds):
        k = ctx.ap(15, lab.lower()[:5], 0.5)
        base = 640
        # basket
        c.drawPath(catmull([(x - 170, base - 40), (x + 170, base - 40), (x + 140, base + 60), (x - 140, base + 60)],
                           tension=0.2), fill("#c08a4a"))
        for j in range(5):
            c.drawLine(x - 160 + j * 8, base - 30 + j * 18, x + 160 - j * 8, base - 30 + j * 18, stroke("#9a6a32", 4))
        bounce = 1.0 + 0.1 * math.sin(min(1, k) * math.pi) if k < 1 else 1.0
        sz = 58 if kind != "pineapple" else 64
        for row in range(2):
            for col in range(3 - row):
                fx = x - 90 + col * 90 + row * 45
                fy = base - 60 - row * 70
                if kind == "papaya" and row == 1:
                    fruit(c, "papaya_half", fx, fy, sz * bounce)
                else:
                    fruit(c, kind, fx, fy, sz * bounce, angle=(col - 1) * 12)
        label_pill(c, lab, x, base + 170, 56, appear=k, bg="#fff3c4")
    # taste: mango slice in Andrei's hand + "Mmm"
    tk = ctx.ap(15, "Gustă", 0.5)
    if tk > 0 and card(c, W / 2, 330, 600, 230, appear=tk * (1 - ctx.ap(16, "Și", 0.5))):
        draw_text(c, "Gustă!", -120, 30, 70, "#c0532a", weight=800)
        fruit(c, "mango", 150, 0, 70)
        c.restore()
    if ctx.ap(16, "Mmm") > 0:
        label_pill(c, "Mmm, ce dulci sunt!", W / 2, 330, 58, appear=ctx.ap(16, "Mmm") * (1 - ctx.ap(16, "Și", 0.5)),
                   bg="#ffe7e0", border="#e0435a")
        for k2 in range(3):
            heart(c, W / 2 - 320 + k2 * 320, 230 - (ctx.T * 40 + k2 * 30) % 80, 22)


def sh_s3_taste(c, ctx, t):
    """Andrei and Kofi at the stall after 'Ce fructe sunt acestea?' / taste reaction close."""
    ltr = Track([(ctx.at(14), dict(turn=0.5, armR=(95, 25), handR="point", brows=0.8, look=(0.6, 0.4)))])
    rtr = Track([(ctx.at(14), dict(turn=-0.5, armR=(60, 90), handR="open"))])
    kofi_andrei_market(c, ctx, t, ltr, rtr, zoom=1.4, xoff=-60)


def speech_bubble(c, x, y, text, size=46, appear=1.0, tail=(0, 60), bg="#ffffff", border="#5a3320"):
    if appear <= 0:
        return
    k = ease_out_back(min(1, appear))
    f = font(size, "Baloo2", 700)
    w = f.measureText(text) + size * 1.2
    h = size * 1.7
    c.save(); c.translate(x, y); c.scale(k, k)
    b = union(rrect(-w / 2, -h / 2, w, h, h / 2),
              poly([(-16, h / 2 - 4), (16, h / 2 - 4), (tail[0], h / 2 + tail[1] * 0.5)]))
    c.drawPath(b, blurred("#000000", 6, 70))
    c.drawPath(b, fill(bg)); c.drawPath(b, stroke(border, 4))
    draw_text(c, text, 0, size * 0.35, size, "#3a2010", weight=700)
    c.restore()


def sh_s3_lang(c, ctx, t):
    ltr = Track([(ctx.at(16, "Și"), dict(turn=0.5, armR=(60, 80), handR="open", brows=0.6))])
    rtr = Track([(ctx.at(17), dict(turn=-0.4, armR=(70, 80), handR="open")),
                 (ctx.at(17, "Dar"), dict(armR=(110, 30), armL=(110, 30), handL="open")),
                 (ctx.at(17, "Eu"), dict(armR=(30, 130), armL=(8, 12)))])
    kofi_andrei_market(c, ctx, t, ltr, rtr, zoom=1.3)
    label_pill(c, "limba oficială: engleza", W / 2, 140, 54, appear=ctx.ap(17, "oficială") * (1 - ctx.ap(17, "Dar", 0.5)),
               bg="#fff3c4")
    speech_bubble(c, 1480, 330, "Hello!", 54, appear=ctx.ap(17, "engleza") * (1 - ctx.ap(17, "Dar", 0.5)))
    k = ctx.ap(17, "școală", 0.4) * (1 - ctx.ap(17, "Dar", 0.5))
    if k > 0 and card(c, 300, 300, 260, 220, appear=k):
        c.drawPath(poly([(-90, 10), (0, -60), (90, 10)]), fill("#8a4a2a"))
        cel(c, rrect(-70, 10, 140, 70, 4), "#f4e6c8", lw=2.6)
        c.drawRect(skia.Rect(-14, 40, 14, 80), fill("#6b4022"))
        draw_text(c, "școală", 0, 115, 34, "#5a3320", weight=700)
        c.restore()
    many = ctx.ap(17, "multe", 0.6) * (1 - ctx.ap(17, "Eu", 0.5))
    for i, (x, y) in enumerate(((300, 260), (620, 180), (1300, 190), (1620, 300), (960, 300))):
        speech_bubble(c, x, y, "...", 50, appear=many * ramp(many, i * 0.1, 0.3) if many < 1 else many)
    label_pill(c, "multe alte limbi", W / 2, 470, 48, appear=many)
    speech_bubble(c, 1480, 300, "English", 48, appear=ctx.ap(17, "engleza", occ=2) * (1 - ctx.ap(17, "Vezi", 0.4)))
    speech_bubble(c, 1480, 430, "Twi: Akwaaba!", 48, appear=ctx.ap(17, "twi") * (1 - ctx.ap(17, "Vezi", 0.4)),
                  bg="#fff3c4")


def sh_s3_kente(c, ctx, t):
    """kente: hand-woven in narrow strips that are then sewn together."""
    c.drawRect(skia.Rect(0, 0, W, H), grad_paint(rad_grad((W / 2, H / 2), W * 0.7, ["#f8e0b0", "#e8b878", "#b8783e"])))
    c.drawPaint(noise_paint(0.01, 3, 8, 0.12, blend=skia.BlendMode.kMultiply))
    sew = eramp(ctx.T, ctx.at(17, "cusute") - 0.3, 1.0)
    weave = eramp(ctx.T, ctx.at(17, "țese"), 1.4)
    if ctx.T < ctx.at(17, "Se țese"):
        # the cloth is unrolled and shown
        kente(c, 560, 180, 800, 640, t=ctx.T, wave=1.0, seed=3)
        c.drawRect(skia.Rect(540, 170, 1380, 184), fill("#8a5a30"))
    else:
        # strips: separate, then slide together and get stitched
        strips = 7
        sw = 800 / strips
        for i in range(strips):
            gap = (1 - sew) * 46
            x = 560 + i * (sw + gap) - (strips - 1) * gap / 2
            h = 640 * min(1.0, weave * 1.2 - i * 0.03) if weave < 1 else 640
            if h <= 0:
                continue
            c.save()
            c.clipRect(skia.Rect(x, 180, x + sw, 180 + h))
            c.translate(x - 560 - i * sw, 0)
            kente(c, 560, 180, 800, 640, t=0, wave=0.0, seed=3)
            c.restore()
            c.drawRect(skia.Rect(x, 180, x + sw, 180 + h), stroke(LINE, 2))
        if 0 < weave < 1:
            # shuttle going back and forth
            sx = 560 + 400 + math.sin(ctx.T * 10) * 380
            c.drawPath(capsule(sx - 40, 170, sx + 40, 170, 10), fill("#8a5a30"))
    label_pill(c, "kente", 960, 110, 64, appear=ctx.ap(17, "kente"), bg="#fff3c4")
    label_pill(c, "țesut de mână", 330, 400, 46, appear=ctx.ap(17, "mână"))
    label_pill(c, "fâșii înguste", 1600, 400, 46, appear=ctx.ap(17, "fâșii"))
    label_pill(c, "cusute împreună", 960, 930, 50, appear=ctx.ap(17, "cusute"))


def sh_s3_music(c, ctx, t):
    cam = {"x": 0, "zoom": 1.1, "y": -20}
    ghana_street(c, t=ctx.T, cam=cam, flag=True)
    beat = (ctx.T * 2.2) % 1.0
    layer(c, cam, 0.9)
    drum(c, 440, 1010, 0.9, ctx.T, hit=1 - beat)
    e = Extra(seed=81, adult=True, palette="ghana", outfit=("#c8322a", "#26335e"))
    e.draw(c, 600, 1010, 0.62, act(ctx, "drummer", base=dict(turn=-0.5, armL=(40, 80 + 40 * (1 - beat)), handL="open",
                                                              armR=(40, 80 + 40 * beat), handR="open", smile=0.9)))
    for i in range(4):
        d = Extra(seed=90 + i, adult=i % 2 == 0, palette="ghana",
                  outfit=(("#f2b51c", "#1f8a4a"), ("#2f6fb8", "#f4efe6"), ("#c8322a", "#f2b51c"), ("#1f8a4a", "#26335e"))[i])
        ph = ctx.T * 4.4 + i
        pose = dict(turn=math.sin(ph * 0.5) * 0.4, armL=(120 + 30 * math.sin(ph), 40), armR=(120 - 30 * math.sin(ph), 40),
                    handL="open", handR="open", bob=-abs(math.sin(ph)) * 18, smile=1.0, legL=(8 + 8 * math.sin(ph), 6),
                    legR=(8 - 8 * math.sin(ph), 6))
        d.draw(c, 880 + i * 250, 1020, 0.62 if d.adult else 0.7, act(ctx, f"dancer{i}", base=pose))
    c.restore()
    # music notes
    for k in range(6):
        ph = (ctx.T * 0.6 + k / 6) % 1.0
        x = 300 + k * 260 + math.sin(ph * 6 + k) * 30
        y = 700 - ph * 500
        c.saveLayerAlpha(None, int(255 * (1 - ph)))
        c.drawCircle(x, y, 14, fill("#5a3320")); c.drawLine(x + 12, y, x + 12, y - 50, stroke("#5a3320", 5))
        c.drawLine(x + 12, y - 50, x + 34, y - 40, stroke("#5a3320", 5))
        c.restore()
    label_pill(c, "muzică și dans", W / 2, 140, 58, appear=ctx.ap(17, "muzica"), bg="#fff3c4")
    for i, (key, lab, x) in enumerate((("sărbători", "la sărbători", 420), ("nunți", "la nunți", 960),
                                       ("stradă", "pe stradă", 1500))):
        label_pill(c, lab, x, 260, 42, appear=ctx.ap(17, key))


def school_kids(c, ctx, t, cam, n=7, y=930, sc=0.68, seed=3, game=True):
    rnd = random.Random(seed)
    layer(c, cam, 0.85)
    kids = []
    for i in range(n):
        x = 120 + i * 270 + rnd.uniform(-50, 50)
        yy = y + rnd.uniform(-30, 30)
        kids.append((yy, i, x))
    kids.sort()
    for yy, i, x in kids:
        e = Extra(seed=200 + seed * 10 + i, adult=False, palette="ghana", outfit=("#e0a62a", "#6b4426"))
        ph = ctx.T * 3 + i
        turn = rnd.choice((-0.6, -0.3, 0.3, 0.6))
        pose = dict(turn=turn, smile=0.9, armL=(10 + 6 * math.sin(ph * 0.3), 14), armR=(12, 16),
                    look=(0.5 if turn < 0 else -0.5, 0))
        if not game and i % 3 == 0:
            pose.update(armR=(60, 100), handR="open")
        if game and i == 4:
            yy = yy - abs(math.sin(ctx.T * 5)) * 50
            pose.update(armL=(70, 20), armR=(70, 20), turn=0.0)
        if game and i in (3, 5):
            pose.update(turn=0.5 if i == 3 else -0.5, armR=(60 + 40 * math.cos(ctx.T * 5), 20))
        s = sc * (0.94 + 0.12 * (yy - y + 30) / 60)
        e.draw(c, x, yy, s, act(ctx, f"kid{i}", base=pose))
        if game and i in (3, 5):
            kids_hand = (x, yy)
    if game:
        xs = {i: x for _, i, x in kids}
        x0, x1 = xs[3] + 30, xs[5] - 30
        ph = ctx.T * 5
        p = skia.Path(); p.moveTo(x0, y - 190)
        p.quadTo((x0 + x1) / 2, y - 190 + math.cos(ph) * 220, x1, y - 190)
        c.drawPath(p, stroke("#c8322a", 6))
    c.restore()


def sh_s3_school(c, ctx, t):
    cam = cam_lerp({"x": 0, "zoom": 1.05}, {"x": -40, "zoom": 1.12}, ramp(t, 0, 20))
    ghana_school(c, t=ctx.T, cam=cam)
    school_kids(c, ctx, t, cam, game=False)
    pl, pr = two_shot(c, ctx, cam, A_TRV, KOFI_S, Track([(ctx.at(18), dict(armR=(150, 40), handR="open", brows=1.0,
                                                                            turn=0.3, look=(0.3, -0.2)))]),
                      Track([(ctx.at(19), dict(armR=(70, 80), handR="open"))]),
                      lx=700, rx=1240, y=1130, sc=1.15)
    label_pill(c, "uniformă", 1500, 300, 54, appear=ctx.ap(18, "uniformă"), bg="#fff3c4",
               pointer=to_screen(cam, 0.85, 1360, 760))


def sh_s3_learn(c, ctx, t):
    paper_bg(c)
    icons = (("citim", "citim", 330), ("scriem", "scriem", 760), ("socotim", "socotim", 1180), ("natură", "natură", 1590))
    for i, (key, lab, x) in enumerate(icons):
        k = ctx.ap(19, key, 0.45)
        if k > 0 and card(c, x, 480, 330, 380, appear=k):
            if i == 0:
                c.drawPath(poly([(-110, -40), (0, -10), (0, 90), (-110, 60)]), fill("#2f6fa8"))
                c.drawPath(poly([(110, -40), (0, -10), (0, 90), (110, 60)]), fill("#3f8ac8"))
                for j in range(4):
                    c.drawLine(-90, -14 + j * 18, -16, 6 + j * 18, stroke("#ffffff", 3))
            elif i == 1:
                c.save(); c.rotate(-35)
                cel(c, rrect(-90, -12, 160, 24, 4), "#f2c21c", lw=2.6, rim=False)
                c.drawPath(poly([(-90, -12), (-124, 0), (-90, 12)]), fill("#f3d9b0"))
                c.restore()
                draw_text(c, "abc", 20, 90, 50, "#2a4a7a", name="Nunito", weight=800)
            elif i == 2:
                draw_text(c, "2 + 3 = 5", 0, 30, 64, "#2a4a7a", name="Nunito", weight=900)
            else:
                leaf(c, -20, 60, 140, -70, color="#4f9a3a", width=0.5, lw=2.6)
                leaf(c, 20, 60, 110, -120, color="#6fb04a", width=0.5, lw=2.6)
            draw_text(c, lab, 0, 160, 46, "#5a3320", weight=800)
            c.restore()


def sh_s3_play(c, ctx, t):
    cam = {"x": 0, "zoom": 1.0}
    ghana_school(c, t=ctx.T, cam=cam)
    school_kids(c, ctx, t, cam, n=6, y=960, sc=0.7, seed=4, game=True)
    # football bouncing
    ph = (ctx.T * 1.4) % 1.0
    bx = 300 + 600 * ph
    by = 1000 - abs(math.sin(ph * math.pi * 2)) * 160
    football(c, bx, by, 44, rot=ctx.T * 300)
    k = ctx.ap(19, "fotbal")
    label_pill(c, "fotbal", 420, 300, 54, appear=k, bg="#fff3c4")
    label_pill(c, "coarda", 1500, 300, 54, appear=ctx.ap(19, "coarda"), bg="#fff3c4")
    # Andrei loves football too
    if ctx.T > ctx.at(20) - 0.4:
        p = act(ctx, "Andrei", base=dict(turn=0.3, armL=(140, 40), armR=(140, 40), handL="fist", handR="fist",
                                         smile=1.0, brows=0.8))
        layer(c, cam, 1.0)
        A_TRV.draw(c, 900, 1150 + (1 - eramp(ctx.T, ctx.at(20) - 0.4, 0.5)) * 400, 1.25, p)
        c.restore()
        label_pill(c, "Și eu iubesc fotbalul!", 960, 160, 52, appear=ctx.ap(20, "iubesc") * (1 - ctx.ap(20, "Școala", 0.4)),
                   bg="#e3f0ff", border="#4a7ab0")


def sh_s3_compare(c, ctx, t):
    """Școala ta e puțin diferită ... dar seamănă mult -> Toți copiii au nevoie de ..."""
    paper_bg(c)
    if ctx.T < ctx.at(21):
        k = ctx.ap(20, "Școala", 0.5)
        for i, (lab, col, outfit) in enumerate((("Ghana", "#2f8a4a", ("#e0a62a", "#6b4426")),
                                                ("România", "#2f6fb8", ("#d63a2f", "#26335e")))):
            x = 560 + i * 800
            if card(c, x, 520, 640, 700, appear=k, bg="#fffaf0"):
                draw_text(c, lab, 0, -270, 56, col, weight=800)
                c.drawRect(skia.Rect(-240, -180, 240, 120), fill("#f4e6c8" if i == 0 else "#e8eef6"))
                c.drawRect(skia.Rect(-240, -180, 240, 120), stroke(LINE, 3))
                c.drawRect(skia.Rect(-150, -150, 150, -40), fill("#2a4a3a"))
                draw_text(c, "abc 123", 0, -80, 44, "#ffffff", name="Nunito", weight=800)
                for j in range(3):
                    e = Extra(seed=300 + i * 5 + j, adult=False, palette=("ghana", "romania")[i], outfit=outfit)
                    e.draw(c, -150 + j * 150, 300, 0.42, act(ctx, f"cmp{i}{j}", base=dict(turn=0.1, smile=0.9)))
                c.restore()
        k2 = ctx.ap(20, "seamănă", 0.5)
        if k2 > 0:
            draw_text(c, "≈", W / 2, 560, 160 * ease_out_back(min(1, k2)), "#c0532a", weight=800)
    else:
        needs = (("școală", "școală", 0), ("familie", "familie", 1), ("prieteni", "prieteni", 2), ("joacă", "joacă", 3))
        draw_text(c, "Toți copiii au nevoie de:", W / 2, 200, 70, "#5a3320", weight=800) if ctx.ap(21, "Toți") > 0 else None
        for key, lab, i in needs:
            k = ctx.ap(21, key, 0.45)
            x = 330 + i * 420
            if k > 0 and card(c, x, 560, 340, 380, appear=k):
                if i == 0:
                    c.drawPath(poly([(-100, -20), (0, -90), (100, -20)]), fill("#8a4a2a"))
                    cel(c, rrect(-80, -20, 160, 90, 4), "#f4e6c8", lw=2.6)
                elif i == 1:
                    heart(c, 0, -20, 80)
                elif i == 2:
                    for j in range(3):
                        e = Extra(seed=400 + j, adult=False, palette=("ghana", "ecuador", "romania")[j])
                        e.draw(c, -90 + j * 90, 90, 0.3, act(ctx, f"fr{j}", base=dict(turn=0, smile=1.0, armL=(60, 20),
                                                                                       armR=(60, 20))))
                else:
                    football(c, 0, -10, 60, rot=ctx.T * 90)
                draw_text(c, lab, 0, 150, 50, "#5a3320", weight=800)
                c.restore()


def sh_s3_bye(c, ctx, t):
    cam = {"x": 0, "zoom": 1.25, "y": -40}
    ghana_street(c, t=ctx.T, cam=cam)
    crowd(c, ctx.T, cam, n=6, seed=21, y=880, scale=0.6, depth=0.8)
    leave = eramp(ctx.T, ctx.at(23, "Salută"), 2.2)
    ltr = Track([(ctx.at(22), dict(turn=0.5, armR=(100, 30), handR="open", smile=1.0, brows=0.6)),
                 (ctx.at(22, "Acum"), dict(armR=(150, 40), handR="wave")),
                 (ctx.at(23), dict(armR=(150, 40), handR="wave", turn=-0.6))])
    rtr = Track([(ctx.at(22), dict(turn=-0.5, smile=1.0)),
                 (ctx.at(23), dict(armR=(150, 40), handR="wave", smile=1.0, brows=0.6))])
    layer(c, cam, 1.0)
    pr = act(ctx, "Kofi", base=dict(turn=-0.5), track=rtr)
    KOFI.draw(c, 1240, 1080, 1.3, pr)
    pl = act(ctx, "Andrei", base=dict(turn=0.5), track=ltr, stride=math.sin(ctx.T * 8) * leave * 0.8)
    A_TRV.draw(c, 720 - leave * 700, 1080, 1.25, pl)
    c.restore()
    label_pill(c, "Drum bun!", 1240, 230, 56, appear=ctx.ap(23, "Drum") * 1.0, bg="#fff3c4")


def sh_map_ecuador(c, ctx, t):
    route_shot(c, t, ROUTE_GH_EC, (-10, 8, 2.0), (-45, 0, 2.0), 4.0, "Ghana", "Ecuador", "Ecuador", "#c0392b",
               hl=(("ECU", "#e0c030", ramp(t, 2.6, 0.5)),))


# =====================================================================================================
# SCENE 4 – Ecuador
# =====================================================================================================
def sh_s4_map(c, ctx, t):
    cam = map_cam_lerp((-45, 0, 2.0), (-70, -8, 3.0), eramp(t, 0, 3.5))
    MAP.draw(c, cam, highlight=(("ECU", "#e0c030", 1.0),), equator=1.0, t=ctx.T)
    label_pill(c, "Oceanul Atlantic", *map_pt(-30, 2, cam), 46, appear=ctx.ap(24, "Oceanul"), bg="#e3f0ff",
               border="#4a7ab0")
    label_pill(c, "America de Sud", *map_pt(-58, -14, cam), 52, appear=ctx.ap(24, "America"))
    x, y = map_pt(-78.4, -1.5, cam)
    label_pill(c, "Ecuador", x - 60, y - 140, 52, appear=ctx.ap(24, "Ecuador"), pointer=(x, y), bg="#fff3c4")
    passport_stamp(c, "Ecuador", W - 260, H - 230, 230, appear=1.0, color="#c0392b", rot=-8)
    scene_title(c, ctx.T - ctx.at(24), "4. A doua destinație: Ecuador, America de Sud")


def sh_s4_flag(c, ctx, t):
    c.drawRect(skia.Rect(0, 0, W, H), grad_paint(lin_grad((0, 0), (0, H), ["#3f7fc8", "#9fc8ec", "#e0f0f8"])))
    cloud(c, 1500 - t * 6, 180, 120, a=220)
    fx, fy, fw = 520, 230, 900
    draw_flag(c, "EC", fx, fy, fw, t=ctx.T, pole_h=900)
    fh = fw * 2 / 3
    label_pill(c, "galben", fx + fw + 170, fy + fh * 0.22, 50, appear=ctx.ap(24, "galben"), pointer=(fx + fw - 80, fy + fh * 0.22))
    label_pill(c, "albastru", fx + fw + 190, fy + fh * 0.62, 50, appear=ctx.ap(24, "albastru"),
               pointer=(fx + fw - 80, fy + fh * 0.62))
    label_pill(c, "roșu", fx + fw + 160, fy + fh * 0.88 + 20, 50, appear=ctx.ap(24, "roșu"),
               pointer=(fx + fw - 80, fy + fh * 0.88))
    label_pill(c, "stema țării", fx + fw / 2, fy + fh + 120, 50, appear=ctx.ap(24, "stema"),
               pointer=(fx + fw / 2, fy + fh * 0.5 + 40))


def andes_two(c, ctx, t, ltr=None, rtr=None, cam=None, ls=1.25):
    cam = cam or {"x": 0, "zoom": 1.2, "y": -40}
    ecuador_andes(c, t=ctx.T, cam=cam)
    layer(c, cam, 0.95)
    hummingbird(c, 1650 + math.sin(ctx.T * 0.7) * 120, 560 + math.sin(ctx.T * 1.3) * 40, 0.9, ctx.T, facing=-1)
    c.restore()
    return two_shot(c, ctx, cam, A_TRV, SOFIA, ltr, rtr, lname="Andrei", rname="Sofia", lx=700, rx=1220, y=1090,
                    sc=ls)


def sh_s4_hola(c, ctx, t):
    sin_ = eramp(ctx.T, ctx.at(25) - 1.0, 0.9)
    ltr = Track([(ctx.at(24, "Steagul"), dict(turn=0.4)),
                 (ctx.at(26), dict(armR=(150, 40), handR="wave", smile=1.0)),
                 (ctx.at(26, "Ce"), dict(armR=(60, 80), handR="open", brows=0.8))])
    rtr = Track([(ctx.at(25), dict(armR=(150, 40), handR="wave", smile=1.0, brows=0.8)),
                 (ctx.at(25, "Eu"), dict(armR=(30, 130), handR="open")),
                 (ctx.at(25, "Bine"), dict(armR=(100, 30), armL=(100, 30), handL="open", handR="open")),
                 (ctx.at(26), dict(armR=(8, 12), armL=(8, 12))),
                 (ctx.at(27), dict(armR=(60, 90), handR="open"))])
    cam = cam_lerp({"x": -60, "zoom": 1.15, "y": -30}, {"x": 20, "zoom": 1.25, "y": -40}, ramp(t, 0, 16))
    andes_two(c, ctx, t, ltr, rtr, cam)
    label_pill(c, "¡Hola! ¡Buenos días!", 1220, 170, 58, appear=ctx.ap(25, "Hola") * (1 - ctx.ap(25, "Eu", 0.5)),
               bg="#fff3c4")
    label_pill(c, "Sofia", 1500, 360, 50, appear=ctx.ap(25, "Sofia") * (1 - ctx.ap(26, None, 0.5)), bg="#ffe7c4")
    label_pill(c, "¡Buenos días! = Bună dimineața!", W / 2, 170, 56, appear=ctx.ap(27, "bună"), bg="#fff3c4")
    label_pill(c, "limba spaniolă", W / 2, 290, 46, appear=ctx.ap(27, "spaniola"))


def sh_s4_equator_map(c, ctx, t):
    cam = map_cam_lerp((-70, -5, 3.0), (-78, -1, 7.0), eramp(t, 0, 2.5))
    MAP.draw(c, cam, highlight=(("ECU", "#e0c030", 1.0),), equator=0.0, t=ctx.T)
    prog = eramp(ctx.T, ctx.at(27, "Ecuatorul"), 1.6)
    equator_on_map(c, cam, prog, ctx.T)
    x, y = map_pt(-78.5, -1.5, cam)
    label_pill(c, "Ecuatorul trece prin Ecuador", W / 2, 160, 54, appear=ctx.ap(27, "trece"), bg="#ffe9e4",
               border="#d33a2c")
    label_pill(c, "Ecuador = ecuator (în spaniolă)", W / 2, 920, 56, appear=ctx.ap(27, "Ecuador", occ=1), bg="#fff3c4")
    qx, qy = map_pt(-78.47, -0.18, cam)
    pin(c, qx, qy, ctx.ap(27, "trece", 0.4))


def sh_s4_line(c, ctx, t):
    """Andrei stands on the painted equator line, one foot in each hemisphere."""
    cam = {"x": 0, "zoom": 1.25, "y": -40}
    ecuador_andes(c, t=ctx.T, cam=cam)
    layer(c, cam, 1.0)
    c.drawPath(poly([(880, 1300), (1040, 1300), (1000, 900), (960, 900)]), fill("#f2c21c"))
    c.drawPath(poly([(950, 1300), (970, 1300), (982, 900), (978, 900)]), fill("#d33a2c"))
    jump = abs(math.sin(min(1.0, max(0.0, (ctx.T - ctx.at(28, "Super")) / 0.5)) * math.pi)) * 60
    p = act(ctx, "Andrei", base=dict(turn=0.0, armL=(100, 20), armR=(100, 20), handL="open", handR="open", smile=1.0,
                                     brows=0.9, legL=(14, 0), legR=(14, 0)))
    A_TRV.draw(c, 970, 1090 - jump, 1.3, p)
    c.restore()
    label_pill(c, "emisfera nordică", 470, 760, 46, appear=ctx.ap(28, "linia"), bg="#e3f0ff", border="#4a7ab0")
    label_pill(c, "emisfera sudică", 1470, 760, 46, appear=ctx.ap(28, "linia"), bg="#fff0dc", border="#e07b1f")
    label_pill(c, "Ecuator", 970, 180, 56, appear=ctx.ap(28, "mijlocul"), bg="#ffe9e4", border="#d33a2c")
    if ctx.ap(28, "Super") > 0:
        label_pill(c, "Super!", 1320, 330, 64, appear=ctx.ap(28, "Super"), bg="#fff3c4")


def sh_s4_quito(c, ctx, t):
    cam = cam_lerp({"x": 0, "zoom": 1.0}, {"x": -30, "zoom": 1.08}, ramp(t, 0, 11))
    ecuador_andes(c, t=ctx.T, cam=cam)
    qx, qy = to_screen(cam, 0.5, 980, 690)
    label_pill(c, "Quito – capitala", qx + 200, qy - 260, 52, appear=ctx.ap(29, "Quito"), pointer=(qx, qy - 20),
               bg="#fff3c4")
    label_pill(c, "Munții Anzi", 360, 420, 48, appear=ctx.ap(29, "Anzi"))
    # altitude: almost 3 km
    k = ctx.ap(29, "trei", 0.8)
    if k > 0:
        x = 1720
        y0, y1 = 980, 980 - 560 * ease(k)
        c.drawLine(x, y0, x, y1, stroke("#ffffff", 14, 200))
        c.drawLine(x, y0, x, y1, stroke("#c0532a", 8))
        c.drawPath(poly([(x - 20, y1 + 10), (x, y1 - 24), (x + 20, y1 + 10)]), fill("#c0532a"))
        label_pill(c, "aproape 3 km", x - 40, y1 - 70, 46, appear=k, bg="#fff3c4")
    cx_, cy_ = to_screen(cam, 0.12, 830, 262)
    label_pill(c, "vulcani cu zăpadă", 1380, 250, 46, appear=ctx.ap(29, "vulcanii") * (1 - ctx.ap(29, "Cel", 0.4)),
               pointer=to_screen(cam, 0.12, 1620, 420))
    label_pill(c, "Chimborazo", cx_ - 20, cy_ - 110, 56, appear=ctx.ap(29, "Chimborazo"), pointer=(cx_, cy_ + 10),
               bg="#fff3c4")


def sh_s4_cold(c, ctx, t):
    """Zăpadă? -> the higher you climb, the colder (diagram on the mountain)."""
    c.drawRect(skia.Rect(0, 0, W, H), grad_paint(lin_grad((0, 0), (0, H), ["#3f7fc8", "#9fc8ec", "#e0f0f8"])))
    mountain(c, [(200, 1000), (700, 420), (900, 200), (1020, 210), (1250, 430), (1750, 1000)], "#7a8aa8",
             snow_line=420, haze=0.1, sky="#e0f0f8", seed=5, ridges=True)
    # rainforest at the foot
    for k in range(16):
        c.drawCircle(80 + k * 120, 960 + (k % 3) * 20, 120, fill(("#2f6a2a", "#3f7a2a", "#4f8a3a")[k % 3]))
    c.drawRect(skia.Rect(0, 1000, W, H), fill("#2f5a2a"))
    k = ctx.ap(31, "cu", 0.6)
    arrow(c, 1500, 900, 1150, 330, color="#2a4a7a", w=14, progress=k, bend=-0.1)
    label_pill(c, "mai sus = mai frig", 1520, 520, 50, appear=ctx.ap(31, "frig"), bg="#e3f0ff", border="#4a7ab0")
    if card(c, 960, 140, 220, 200, appear=ctx.ap(31, "frig", 0.4), bg="#eef6ff", border="#4a7ab0"):
        icon_thermo(c, 0, 0, 70, 0.15, col="#3a7ad8")
        c.restore()
    if card(c, 420, 760, 260, 220, appear=ctx.ap(31, "cald", 0.4)):
        icon_thermo(c, -60, 0, 70, 0.9)
        icon_drop(c, 60, -10, 44)
        c.restore()
    label_pill(c, "pădurea tropicală: cald și umed", 520, 960, 44, appear=ctx.ap(31, "pădurea"), bg="#e8f6e0",
               border="#3f8a3a")
    if ctx.T < ctx.at(31):
        p = act(ctx, "Andrei", base=dict(turn=0.3, armL=(100, 20), armR=(100, 20), handL="open", handR="open",
                                         brows=1.0, smile=0.0, look=(0.4, -0.6)))
        A_TRV.draw(c, 1600, 1260, 1.3, p)
        label_pill(c, "Zăpadă?", 1560, 420, 60, appear=ctx.ap(30, "Zăpadă"), bg="#e3f0ff", border="#4a7ab0")


def rainforest(c, ctx, t, cam):
    layer(c, cam, 0.0)
    sky(c, "#9fd0b0", "#c8e8c8", "#e0f0d0")
    c.restore()
    layer(c, cam, 0.3)
    rnd = random.Random(5)
    for k in range(30):
        c.drawCircle(-200 + k * 90, 300 + rnd.uniform(-80, 80), rnd.uniform(110, 170), fill(mix("#2f6a3a", "#c8e8c8", 0.45)))
    for k in range(8):
        x = -100 + k * 300
        c.drawRect(skia.Rect(x, 300, x + 30, 1100), fill(mix("#5a4a3a", "#c8e8c8", 0.4)))
    c.restore()
    layer(c, cam, 0.6)
    for k in range(22):
        c.drawCircle(-200 + k * 120, 200 + rnd.uniform(-60, 60), rnd.uniform(120, 180), fill(("#2f6a2a", "#3f7a2a")[k % 2]))
    for k in range(7):
        x = -50 + k * 330
        cel(c, rrect(x, 200, 50, 1000, 18), "#6b4a32", lw=2.6, rim=False)
        # lianas
        p = skia.Path(); p.moveTo(x + 25, 260); p.quadTo(x + 160, 520 + math.sin(ctx.T + k) * 10, x + 300, 300)
        c.drawPath(p, stroke("#4a6a2a", 6))
    c.restore()
    layer(c, cam, 0.9)
    for k in range(14):
        leaf(c, -100 + k * 160, 1000 + (k % 2) * 40, 260, -90 + (k % 5 - 2) * 30, color=("#2f7a3a", "#3f8a3a")[k % 2],
             width=0.5, lw=2.4)
    c.drawRect(skia.Rect(-300, 1020, W + 300, H + 200), fill("#2f4a22"))
    c.restore()


def sh_s4_forest(c, ctx, t):
    cam = {"x": -80 + t * 10, "zoom": 1.05}
    rainforest(c, ctx, t, cam)
    # animals pop on their word
    k = ctx.ap(31, "papagali", 0.5)
    if k > 0:
        parrot(c, 520, 340 + (1 - ease(k)) * -300, 1.5, ctx.T, facing=1, flap=math.sin(ctx.T * 12) * (1 - k))
        label_pill(c, "papagal", 520, 160, 44, appear=k)
    k = ctx.ap(31, "maimuțe", 0.5)
    if k > 0:
        monkey(c, 980, 330 + (1 - ease(k)) * -200, 1.6, ctx.T)
        label_pill(c, "maimuță", 1080, 170, 44, appear=k)
    k = ctx.ap(31, "broaște", 0.5)
    if k > 0:
        leaf(c, 520, 900, 300, -20, color="#3f9a3a", width=0.5)
        frog(c, 620, 860, 1.7 * ease_out_back(min(1, k)), col="#2fa0e0", spots="#1a1a1a")
        frog(c, 820, 930, 1.3 * ease_out_back(min(1, k)), col="#f2a21c", spots="#1a1a1a")
        label_pill(c, "broaște colorate", 700, 740, 44, appear=k)
    k = ctx.ap(31, "colibri", 0.5)
    if k > 0:
        hummingbird(c, 1480, 560, 2.2, ctx.T, facing=-1)
        label_pill(c, "colibri", 1480, 420, 44, appear=k)
    k = ctx.ap(31, "plante", 0.5)
    if k > 0:
        for j in range(5):
            cocoa_flower(c, 1250 + j * 70, 860 - (j % 2) * 40, 14 * ease_out_back(min(1, k)))
        label_pill(c, "mii de plante", 1500, 780, 44, appear=k)


def sh_s4_galapagos(c, ctx, t):
    cam = map_cam_lerp((-82, -1, 5.0), (-88, -0.5, 9.0), eramp(t, 0, 2.0))
    MAP.draw(c, cam, highlight=(("ECU", "#e0c030", 1.0),), equator=1.0, t=ctx.T)
    # Galápagos islands (approximate outlines, Pacific Ocean, ~1000 km west of the mainland)
    isl = [(-91.1, -0.6, 0.55, 0.35), (-90.4, -0.65, 0.25, 0.2), (-89.5, -0.9, 0.2, 0.15), (-90.3, -0.25, 0.18, 0.14),
           (-91.5, -0.3, 0.12, 0.1), (-90.8, 0.3, 0.1, 0.08), (-89.9, -1.3, 0.12, 0.09)]
    for lon, lat, rw, rh in isl:
        x, y = map_pt(lon, lat, cam)
        x2, _ = map_pt(lon + rw, lat, cam)
        rx = abs(x2 - x)
        c.drawOval(skia.Rect(x - rx, y - rx * rh / rw, x + rx, y + rx * rh / rw), fill("#efdcae"))
        c.drawOval(skia.Rect(x - rx, y - rx * rh / rw, x + rx, y + rx * rh / rw), stroke("#8a6a43", 2))
    gx, gy = map_pt(-90.6, -0.6, cam)
    label_pill(c, "Insulele Galápagos", gx, gy - 200, 52, appear=ctx.ap(31, "Galápagos"), pointer=(gx, gy - 30),
               bg="#fff3c4")
    label_pill(c, "Oceanul Pacific", gx - 300, gy + 260, 46, appear=ctx.ap(31, "Galápagos", delay=0.3), bg="#e3f0ff",
               border="#4a7ab0")
    k = ctx.ap(31, "țestoase", 0.5)
    if k > 0 and card(c, 1450, 650, 640, 460, appear=k, bg="#f4f0e0"):
        c.drawRect(skia.Rect(-320, 100, 320, 230), fill("#c8b88a"))
        tortoise(c, -40, 160, 1.3, ctx.T)
        draw_text(c, "țestoasă uriașă", 0, -170, 46, "#5a3320", weight=800)
        c.restore()


def sh_s4_family(c, ctx, t):
    """after school: friends & grandpa; the family grows cocoa."""
    cam = cam_lerp({"x": 60, "zoom": 1.12}, {"x": 0, "zoom": 1.18}, ramp(t, 0, 10))
    plantation(c, t=ctx.T, cam=cam, rays=1.0)
    layer(c, cam, 0.95)
    gp_in = eramp(ctx.T, ctx.at(33, "bunicul") - 0.3, 1.0)
    pp = act(ctx, "Pedro", base=dict(turn=-0.4, armR=(150, 40), handR="wave", smile=1.0, brows=0.5))
    PEDRO.draw(c, 1560 + (1 - gp_in) * 600, 1080, 0.85, pp)
    c.restore()
    plantation_fg_tree(c, t=ctx.T, cam=cam, x=300, h=900)
    ltr = Track([(ctx.at(32), dict(turn=0.5, armR=(60, 80), handR="open", brows=0.6))])
    rtr = Track([(ctx.at(33), dict(turn=-0.3, armR=(60, 90), handR="open")),
                 (ctx.at(33, "bunicul"), dict(armR=(100, 20), handR="point", turn=0.2, look=(0.8, -0.2))),
                 (ctx.at(33, "Familia"), dict(armR=(30, 130), handR="open", turn=-0.3, look=(-0.6, 0)))])
    layer(c, cam, 1.0)
    pr = act(ctx, "Sofia", base=dict(turn=-0.5, smile=0.9), track=rtr, listen_to="Andrei")
    SOFIA.draw(c, 1060, 1090, 1.25, pr)
    pl = act(ctx, "Andrei", base=dict(turn=0.5, smile=0.8), track=ltr, listen_to="Sofia")
    A_TRV.draw(c, 640, 1090, 1.25, pl)
    c.restore()
    label_pill(c, "prietenii", 640, 200, 46, appear=ctx.ap(33, "prietenii") * (1 - ctx.ap(33, "bunicul", 0.4)))
    label_pill(c, "Bunicul Pedro", 1560, 300, 50, appear=ctx.ap(33, "bunicul"), bg="#ffe7c4")
    label_pill(c, "familia cultivă cacao", 760, 160, 50, appear=ctx.ap(33, "Familia"), bg="#fff3c4")


def sh_s4_origin(c, ctx, t):
    """cocoa comes from America; traces older than 5,000 years in Ecuador."""
    paper_bg(c)
    if ctx.T < ctx.at(33, "Oamenii"):
        cam = (-70, -8, 2.2)
        MAP.box = (160, 120, W - 320, H - 240)
        MAP.draw(c, cam, highlight=(("ECU", "#e0c030", 1.0),), equator=0.6, t=ctx.T)
        MAP.box = (0, 0, W, H)
        label_pill(c, "America", 960, 240, 56, appear=ctx.ap(33, "America"), bg="#fff3c4")
        x, y = MAP.proj(-78, -1.5, cam)
    else:
        clay_vessel(c, 760, 860, 1.9)
        # magnifier
        mk = ctx.ap(33, "urme", 0.5)
        if mk > 0:
            mx, my = 960 + 120 * math.sin(ctx.T * 0.8), 560
            c.drawCircle(mx, my, 150, fill("#ffffff", 70))
            c.drawCircle(mx, my, 150, stroke("#5a3320", 14))
            c.drawLine(mx + 106, my + 106, mx + 230, my + 230, stroke("#5a3320", 26))
            for k in range(6):
                c.drawCircle(mx - 60 + k * 24, my + 10 + (k % 2) * 20, 7, fill("#6b3a1e", 200))
        label_pill(c, "urme de cacao", 1420, 420, 50, appear=ctx.ap(33, "urme"))
        label_pill(c, "peste 5.000 de ani", 1420, 560, 60, appear=ctx.ap(33, "cinci"), bg="#fff3c4")
        label_pill(c, "în Ecuador", 1420, 690, 46, appear=ctx.ap(33, "Ecuador"))
        if ctx.T >= ctx.at(34) - 0.2:
            p = act(ctx, "Andrei", base=dict(turn=-0.3, armL=(100, 20), armR=(100, 20), handL="open", handR="open",
                                             brows=1.0, smile=0.8, look=(-0.5, -0.3)))
            kk = eramp(ctx.T, ctx.at(34) - 0.2, 0.5)
            A_TRV.draw(c, 1480, 1300 + (1 - kk) * 400, 1.35, p)
            label_pill(c, "foarte, foarte demult!", 960, 160, 56, appear=ctx.ap(34, "foarte"), bg="#ffe7c4")


def sh_s4_maya(c, ctx, t):
    """Maya and Aztecs: bitter frothy spiced drink; beans used as money."""
    paper_bg(c, "#f2e2c2", "#dcc39a")
    # stepped-fret border (generic Mesoamerican-inspired pattern)
    for y in (60, H - 60):
        for k in range(0, W, 80):
            c.drawPath(poly([(k, y - 16), (k + 40, y - 16), (k + 40, y), (k + 60, y), (k + 60, y + 16), (k + 20, y + 16),
                             (k + 20, y), (k, y)]), fill("#b8683a", 160))
    # stepped temple in the background (generic, simplified)
    tx, ty = 330, 900
    for i in range(5):
        w2 = 260 - i * 44
        c.drawRect(skia.Rect(tx - w2, ty - (i + 1) * 70, tx + w2, ty - i * 70), fill("#c9a47a" if i % 2 else "#bd966b"))
        c.drawRect(skia.Rect(tx - w2, ty - (i + 1) * 70, tx + w2, ty - i * 70), stroke("#8a6a43", 2.5))
    c.drawRect(skia.Rect(tx - 40, ty - 430, tx + 40, ty - 350), fill("#a8784a"))
    c.drawRect(skia.Rect(tx - 16, ty - 395, tx + 16, ty - 350), fill("#5a3a22"))
    c.drawRect(skia.Rect(tx - 30, ty - 350, tx + 30, ty), fill("#d8b88c"))
    label_pill(c, "mayașii și aztecii", W / 2, 170, 58, appear=ctx.ap(35, "mayașii"), bg="#fff3c4")
    if ctx.T < ctx.at(35, "Aztecii foloseau") - 0.2:
        pour = eramp(ctx.T, ctx.at(35, "băutură") - 0.4, 1.0)
        cup_froth(c, 820, 860, 2.0, froth=pour, t=ctx.T)
        # pouring from a height makes the froth
        if 0 < pour < 1 or ctx.T < ctx.at(35, "Dar"):
            clay_vessel(c, 1080, 470, 0.9)
            c.drawLine(1050, 400, 860, 640, stroke("#6b3a1e", 12, int(255 * min(1, pour * 3))))
        for i, (key, lab, y) in enumerate((("amară", "amară", 380), ("spumoasă", "spumoasă", 520),
                                           ("condimente", "cu condimente", 660))):
            label_pill(c, lab, 1460, y, 52, appear=ctx.ap(35, key))
        k = ctx.ap(35, "condimente", 0.5)
        if k > 0:
            chili(c, 1360, 800, 1.6 * ease_out_back(min(1, k)), angle=-15)
            vanilla(c, 1600, 820, 1.4 * ease_out_back(min(1, k)), angle=10)
        k2 = ctx.ap(35, "dulce", 0.5) * (1 - ctx.ap(35, "amară", 0.4))
        if k2 > 0:
            for j in range(3):
                sugar_cube(c, 500 + j * 70, 420, 50, rot=j * 10)
            cross_out(c, 570, 420, 110, k2)
    else:
        # beans as money
        k = ctx.ap(35, "bani", 0.6)
        for j in range(12):
            cocoa_bean(c, 600 + (j % 4) * 60, 600 + (j // 4) * 50, 40, stage="dried", angle=j * 25)
        draw_text(c, "=", 960, 650, 160 * ease_out_back(min(1, max(0.01, k))), "#c0532a", weight=800) if k > 0 else None
        if k > 0:
            avocado(c, 1250, 600, 1.8)
            fruit(c, "mango", 1420, 640, 60)
            tomato_plant  # noqa
            cel(c, ellipse(1340, 720, 46, 40), "#e0432f", lw=2.6)
        label_pill(c, "boabe de cacao = bani", W / 2, 900, 58, appear=k, bg="#fff3c4")
        if ctx.T >= ctx.at(36) - 0.2:
            p = act(ctx, "Andrei", base=dict(turn=-0.2, armL=(140, 40), armR=(140, 40), handL="open", handR="open",
                                             brows=1.0, smile=0.9))
            kk = eramp(ctx.T, ctx.at(36) - 0.2, 0.5)
            A_TRV.draw(c, 1620, 1330 + (1 - kk) * 420, 1.3, p)
            label_pill(c, "Incredibil!", 1600, 330, 60, appear=ctx.ap(36, "Incredibil"), bg="#ffe7c4")


def sh_s4_ship(c, ctx, t):
    """~500 years ago: ships carry cocoa to Europe; sugar is added."""
    if ctx.T < ctx.at(37, "Acolo"):
        cam = (-40, 25, 1.9)
        MAP.draw(c, cam, equator=0.4, t=ctx.T)
        pts = [(-90, 19), (-80, 22), (-60, 28), (-35, 35), (-15, 38), (-6, 37)]
        f = eramp(ctx.T, ctx.at(37, "corăbiile") - 0.6, 2.4)
        head, tan = MAP.route(c, pts, cam, max(0.01, f), color="#8a4b22")
        ang = math.degrees(math.atan2(tan[1], tan[0]))
        c.save(); c.translate(head[0], head[1]); c.scale(0.45, 0.45)
        sailing_ship(c, 0, -60, 1.0, ctx.T, facing=1)
        c.restore()
        label_pill(c, "acum aproape 500 de ani", W / 2, 140, 56, appear=ctx.ap(37, "acum"), bg="#fff3c4")
        label_pill(c, "Europa", *map_pt(10, 50, cam), 54, appear=ctx.ap(37, "Europa"))
        label_pill(c, "America", *map_pt(-95, 35, cam), 48, appear=ctx.ap(37, "acum"))
    else:
        paper_bg(c)
        cup_froth(c, 960, 880, 2.2, froth=0.8, t=ctx.T, col="#e8e0d0")
        k = ctx.ap(37, "zahăr", 0.2)
        for j in range(4):
            ph = clamp01((ctx.T - ctx.at(37, "pună") - j * 0.25) / 0.6)
            if ph > 0:
                sugar_cube(c, 900 + j * 40, lerp(150, 560, ease(ph)), 60, rot=j * 30 + ph * 90)
        label_pill(c, "zahăr", 1380, 400, 62, appear=ctx.ap(37, "zahăr"), bg="#fff3c4")
        # Sofia invites to the plantation
        if ctx.T >= ctx.at(37, "Hai") - 0.3:
            kk = eramp(ctx.T, ctx.at(37, "Hai") - 0.3, 0.5)
            p = act(ctx, "Sofia", base=dict(turn=-0.4, armR=(100, 60), handR="wave", smile=1.0, brows=0.7))
            SOFIA.draw(c, 1580, 1300 + (1 - kk) * 400, 1.3, p)
            label_pill(c, "plantația bunicului", 420, 300, 54, appear=ctx.ap(37, "plantația"), bg="#e8f6e0",
                       border="#3f8a3a")


def build_s34(c0):
    S = []
    S.append(Shot(c0.hold_range("map_ghana")[1], c0.at(8, "Uitați") - 0.2, sh_s3_map, "s3 map"))
    S.append(Shot(c0.at(8, "Uitați") - 0.2, c0.at(8, "Ce") - 0.3, sh_s3_flag, "s3 flag", fade_in=0.4))
    S.append(Shot(c0.at(8, "Ce") - 0.3, c0.at(11, "Mulți") - 0.2, sh_s3_street, "s3 street", fade_in=0.4))
    S.append(Shot(c0.at(11, "Mulți") - 0.2, c0.at(11, "Bunicul") - 0.1, sh_s3_farmers, "s3 farmers", fade_in=0.4))
    S.append(Shot(c0.at(11, "Bunicul") - 0.1, c0.at(12) - 0.2, sh_s3_tetteh, "s3 tetteh", fade_in=0.6))
    S.append(Shot(c0.at(12) - 0.2, c0.at(13, "Capitala") - 0.2, sh_s3_weather, "s3 weather", fade_in=0.5))
    S.append(Shot(c0.at(13, "Capitala") - 0.2, c0.at(13, "Dar") - 0.1, sh_s3_accra, "s3 accra", fade_in=0.4))
    S.append(Shot(c0.at(13, "Dar") - 0.1, c0.at(14) - 0.2, sh_s3_village, "s3 village", fade_in=0.5))
    S.append(Shot(c0.at(14) - 0.2, c0.at(15) - 0.1, sh_s3_taste, "s3 ask fruits", fade_in=0.4))
    S.append(Shot(c0.at(15) - 0.1, c0.at(16, "Și") - 0.1, sh_s3_fruits, "s3 fruits"))
    S.append(Shot(c0.at(16, "Și") - 0.1, c0.at(17, "Vezi") - 0.2, sh_s3_lang, "s3 languages"))
    S.append(Shot(c0.at(17, "Vezi") - 0.2, c0.at(17, "Iar muzica") - 0.1, sh_s3_kente, "s3 kente", fade_in=0.4))
    S.append(Shot(c0.at(17, "Iar muzica") - 0.1, c0.at(18) - 0.3, sh_s3_music, "s3 music", fade_in=0.4))
    S.append(Shot(c0.at(18) - 0.3, c0.at(19, "Învățăm") - 0.2, sh_s3_school, "s3 school", fade_in=0.6))
    S.append(Shot(c0.at(19, "Învățăm") - 0.2, c0.at(19, "În") - 0.1, sh_s3_learn, "s3 learn", fade_in=0.3))
    S.append(Shot(c0.at(19, "În") - 0.1, c0.at(20, "Școala") - 0.2, sh_s3_play, "s3 play", fade_in=0.3))
    S.append(Shot(c0.at(20, "Școala") - 0.2, c0.at(22) - 0.3, sh_s3_compare, "s3 compare", fade_in=0.4))
    m0, m1 = c0.hold_range("map_ecuador")
    S.append(Shot(c0.at(22) - 0.3, m0, sh_s3_bye, "s3 bye", fade_in=0.4))
    S.append(Shot(m0, m1, sh_map_ecuador, "map ecuador", fade_in=0.4))
    S.append(Shot(m1, c0.at(24, "Steagul") - 0.2, sh_s4_map, "s4 map"))
    S.append(Shot(c0.at(24, "Steagul") - 0.2, c0.at(25) - 1.0, sh_s4_flag, "s4 flag", fade_in=0.4))
    S.append(Shot(c0.at(25) - 1.0, c0.at(27, "Știi") - 0.1, sh_s4_hola, "s4 hola", fade_in=0.5))
    S.append(Shot(c0.at(27, "Știi") - 0.1, c0.at(28) - 0.1, sh_s4_equator_map, "s4 equator", fade_in=0.4))
    S.append(Shot(c0.at(28) - 0.1, c0.at(29) - 0.2, sh_s4_line, "s4 line", fade_in=0.4))
    S.append(Shot(c0.at(29) - 0.2, c0.at(30) - 0.2, sh_s4_quito, "s4 quito", fade_in=0.4))
    S.append(Shot(c0.at(30) - 0.2, c0.at(31, "Acolo") - 0.3, sh_s4_cold, "s4 cold", fade_in=0.3))
    S.append(Shot(c0.at(31, "Acolo") - 0.3, c0.at(31, "Iar") - 0.1, sh_s4_forest, "s4 forest", fade_in=0.4))
    S.append(Shot(c0.at(31, "Iar") - 0.1, c0.at(32) - 0.3, sh_s4_galapagos, "s4 galapagos", fade_in=0.4))
    S.append(Shot(c0.at(32) - 0.3, c0.at(33, "Știai") - 0.1, sh_s4_family, "s4 family", fade_in=0.5))
    S.append(Shot(c0.at(33, "Știai") - 0.1, c0.at(35) - 0.2, sh_s4_origin, "s4 origin", fade_in=0.4))
    S.append(Shot(c0.at(35) - 0.2, c0.at(37) - 0.2, sh_s4_maya, "s4 maya", fade_in=0.5))
    p0, _ = c0.hold_range("part2")
    S.append(Shot(c0.at(37) - 0.2, p0, sh_s4_ship, "s4 ship", fade_in=0.5))
    return S
