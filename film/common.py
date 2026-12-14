"""Shared shot helpers: backgrounds, map shots, camera moves, titles."""
import math
import numpy as np
import skia
from .gfx import (W, H, C, mix, darker, lighter, catmull, poly, ellipse, rrect, union, inter, diff, fill, stroke, cel,
                  lin_grad, rad_grad, grad_paint, blurred, LINE, draw_text, ease, ease_out_back, noise_paint,
                  soft_light, lerp)
from .world import WorldMap, label_pill, passport_stamp, journal_page, draw_flag, CITIES
from .props2 import paper_plane

MAP = WorldMap(0, 0, W, H)


def clamp01(x):
    return max(0.0, min(1.0, x))


def ramp(t, t0, dur):
    return clamp01((t - t0) / dur)


def eramp(t, t0, dur):
    return ease(ramp(t, t0, dur))


def cam_lerp(a, b, f):
    return {k: lerp(a.get(k, 0 if k != "zoom" else 1), b.get(k, 0 if k != "zoom" else 1), f) for k in set(a) | set(b)}


def paper_bg(canvas, top="#f6ead2", bottom="#ead6b2"):
    canvas.drawRect(skia.Rect(-50, -50, W + 50, H + 50), grad_paint(lin_grad((0, 0), (0, H), [top, bottom])))
    canvas.drawPaint(noise_paint(0.01, 3, 4, 0.12, blend=skia.BlendMode.kMultiply))


def choco_bg(canvas, t=0.0):
    canvas.drawRect(skia.Rect(-50, -50, W + 50, H + 50),
                    grad_paint(rad_grad((W / 2, H * 0.45), W * 0.8, ["#7a4526", "#4a2714", "#2a150a"], [0, 0.6, 1])))
    # slow swirling cocoa ribbons
    for k in range(5):
        p = skia.Path()
        y0 = 200 + k * 180
        p.moveTo(-100, y0)
        for x in range(-100, W + 200, 160):
            p.lineTo(x, y0 + math.sin(x * 0.004 + t * 0.4 + k) * 60)
        canvas.drawPath(p, stroke("#c8894f", 30, 22))


def map_cam_lerp(a, b, f):
    return tuple(lerp(x, y, f) for x, y in zip(a, b))


def map_shot(canvas, cam, t, highlight=(), tropics=0.0, equator=1.0):
    MAP.draw(canvas, cam, highlight=highlight, tropics=tropics, equator=equator, t=t)


def map_pt(lon, lat, cam):
    x, y = MAP.proj(lon, lat, cam)
    return float(x), float(y)


def pin(canvas, x, y, k=1.0, col="#d8322a"):
    if k <= 0:
        return
    kk = ease_out_back(min(1, k))
    canvas.save(); canvas.translate(x, y); canvas.scale(kk, kk)
    canvas.drawOval(skia.Rect(-12, -4, 12, 6), blurred("#000000", 3, 90))
    p = catmull([(0, 0), (-16, -34), (-14, -50), (0, -58), (14, -50), (16, -34)], tension=0.45)
    cel(canvas, p, col, lw=3, rim=False)
    canvas.drawCircle(0, -42, 6, fill("#ffffff"))
    canvas.restore()


def route_shot(canvas, t, pts, cam0, cam1, dur, label_from, label_to, stamp, stamp_col, hl=()):
    """animated journey on the paper map: camera glides, dotted route with a paper plane, stamp at the end."""
    f = eramp(t, 0.3, dur - 1.6)
    cam = map_cam_lerp(cam0, cam1, eramp(t, 0.0, dur - 0.6))
    MAP.draw(canvas, cam, highlight=hl, equator=0.6, t=t)
    head, tan = MAP.route(canvas, pts, cam, f, color="#c0392b")
    x0, y0 = map_pt(*pts[0], cam)
    x1, y1 = map_pt(*pts[-1], cam)
    pin(canvas, x0, y0, ramp(t, 0.0, 0.4))
    label_pill(canvas, label_from, x0, y0 - 92, 38, appear=ramp(t, 0.1, 0.4))
    if f < 1:
        ang = math.degrees(math.atan2(tan[1], tan[0]))
        paper_plane(canvas, head[0], head[1] - 6, 1.5, ang)
    pin(canvas, x1, y1, ramp(t, dur - 1.4, 0.4), col="#2f8a4a")
    label_pill(canvas, label_to, x1, y1 - 92, 42, appear=ramp(t, dur - 1.3, 0.4))
    passport_stamp(canvas, stamp, W - 300, H - 260, 260, appear=ramp(t, dur - 1.1, 0.5), color=stamp_col, rot=-10)


def title_card(canvas, t, title, sub, alpha=1.0):
    choco_bg(canvas, t)
    a = clamp01(alpha)
    canvas.saveLayerAlpha(None, int(255 * a))
    k = ease_out_back(ramp(t, 0.3, 0.8))
    canvas.save(); canvas.translate(W / 2, 470); canvas.scale(k, k)
    draw_text(canvas, title, 0, 0, 104, "#fff1d6", weight=800)
    canvas.restore()
    draw_text(canvas, sub, W / 2, 590, 48, "#f2c58a", name="Nunito", weight=800) if ramp(t, 1.0, 0.6) > 0 else None
    canvas.restore()


def part_card(canvas, t, num, title):
    choco_bg(canvas, t)
    k = ease_out_back(ramp(t, 0.2, 0.7))
    canvas.save(); canvas.translate(W / 2, H / 2); canvas.scale(k, k)
    draw_text(canvas, f"Partea {num}", 0, -60, 60, "#f2c58a", name="Nunito", weight=800)
    draw_text(canvas, title, 0, 50, 92, "#fff1d6", weight=800)
    canvas.restore()


def scene_title(canvas, t, text, t0=0.2, dur=3.2):
    """small chapter ribbon at the top-left when a scene starts."""
    a = ramp(t, t0, 0.4) * (1 - ramp(t, t0 + dur, 0.5))
    if a <= 0:
        return
    canvas.saveLayerAlpha(None, int(255 * a))
    f_w = len(text) * 24 + 80
    x = 60 - (1 - ease(ramp(t, t0, 0.5))) * 80
    r = skia.RRect.MakeRectXY(skia.Rect(x, 46, x + f_w, 110), 32, 32)
    canvas.drawRRect(r, blurred("#000000", 8, 70))
    canvas.drawRRect(r, fill("#4a2714", 235))
    draw_text(canvas, text, x + 40, 90, 38, "#fff1d6", weight=700, align="left")
    canvas.restore()


def flash_white(canvas, k):
    if k > 0:
        canvas.drawRect(skia.Rect(0, 0, W, H), fill("#fff8ea", int(255 * clamp01(k))))
