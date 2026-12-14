"""The 5 characters from characters.md, built on the shared puppet rig."""
import math
import skia
from .gfx import (C, mix, darker, lighter, catmull, poly, ellipse, rrect, capsule, shifted, union, inter,
                  diff, fill, stroke, cel, flat, lin_grad, grad_paint, blurred, LINE, textured)
from .puppet import Puppet, Pose, az_x, D2R


def region_above(points, top=-2000):
    """Polygon covering everything above a polyline (for hair/hat cut lines)."""
    pts = list(points)
    return poly([(pts[0][0] - 400, pts[0][1])] + pts + [(pts[-1][0] + 400, pts[-1][1]),
                                                       (pts[-1][0] + 400, top), (pts[0][0] - 400, top)])


def proj(az_list, t, R, sort=True):
    out = []
    for az, y in az_list:
        x, c = az_x(az, t, R)
        out.append((x, y, c))
    return out


def flag_ro(canvas, x, y, w, h, line=True):
    for i, col in enumerate(("#002b7f", "#fcd116", "#ce1126")):
        canvas.drawRect(skia.Rect(x + i * w / 3, y, x + (i + 1) * w / 3, y + h), fill(col))
    if line:
        canvas.drawRect(skia.Rect(x, y, x + w, y + h), stroke(LINE, 1.6))



def face_window(t, Rx, Ry, cy, top, half_angle=68):
    """Region of the visible face (between the ears) for a head turned by t: hair is cut away here."""
    td = t * 90
    xl = Rx * math.sin(max(-90, -half_angle + td) * D2R)
    xr = Rx * math.sin(min(90, half_angle + td) * D2R)
    cx, w = (xl + xr) / 2, (xr - xl) / 2
    return union(ellipse(cx, cy + 14, w, Ry * 0.95), rrect(cx - w, top, 2 * w, cy + 14 - top, 10))


class Child(Puppet):
    hair_shine = None

    def hair_cut_points(self, t, Rx, cy, back):
        """fringe line: list of (az, y)."""
        return [(-100, cy + 4), (-80, cy - 4), (-50, cy - 22), (-25, cy - 18), (0, cy - 24), (25, cy - 17),
                (50, cy - 22), (80, cy - 4), (100, cy + 4)]

    def hair_shape(self, S, t, Rx, Ry, cy, back):
        R = Rx + 5
        skull = ellipse(0, cy - 8, R, Ry * 0.98)
        if back:
            return inter(skull, region_above([(-R, cy + 28), (R, cy + 28)]))
        pts = []
        for az, y in self.hair_cut_points(t, Rx, cy, back):
            x, c = az_x(az, t, R)
            if c < 0:  # behind: clamp to silhouette edge (or drop it in side views)
                if abs(t) >= 0.8:
                    continue
                x = R * (1 if x > 0 else -1)
            pts.append((x, y))
        pts.sort(key=lambda p: p[0])
        hp = inter(skull, region_above(pts))
        return union(hp, self.back_of_head(t, R, cy, self.nape))

    nape = 26

    def back_of_head(self, t, R, cy, nape):
        """Hair covering the back of the skull in 3/4 and side views."""
        s = math.sin(t * 90 * D2R)
        if abs(s) < 0.05:
            return skia.Path()
        ex, _ = az_x(-90 if s > 0 else 90, t, R)   # the ear that faces the camera
        skull = ellipse(0, cy - 8, R, 52 * 0.98)
        if s > 0:
            reg = poly([(-400, -2000), (ex - 2, -2000), (ex - 2, cy - 6), (ex - 14, cy + nape), (-400, cy + nape)])
        else:
            reg = poly([(400, -2000), (ex + 2, -2000), (ex + 2, cy - 6), (ex + 14, cy + nape), (400, cy + nape)])
        return inter(skull, reg)


# =====================================================================================
class Andrei(Child):
    name = "Andrei"

    def hair_cut_points(self, t, Rx, cy, back):
        # soft, rounded hairline swept to one side (no zigzag points between the brows)
        return [(-100, cy + 6), (-86, cy - 8), (-72, cy - 24), (-56, cy - 36), (-38, cy - 42), (-20, cy - 44),
                (0, cy - 43), (18, cy - 41), (36, cy - 40), (52, cy - 36), (66, cy - 30), (78, cy - 20),
                (88, cy - 8), (100, cy + 6)]
    skin = "#f6cfb0"
    eye_iris = "#8a5a2b"       # warm hazel-brown
    hair = "#6e3d1f"           # chestnut brown

    def __init__(self, outfit="B"):
        super().__init__()
        self.outfit = outfit   # "A" winter, "B" travel

    # ---------------- clothes
    def sleeve(self):
        if self.outfit == "A":
            return "#d63a2f", 1.9
        if self.outfit == "F":
            return "#fbfbf8", 1.8
        return "#a9dc8e", 0.42

    def cuff(self, canvas, x, y, ang, r, color):
        canvas.drawCircle(x, y, r * 0.95, fill(darker(color, 0.3)))

    def draw_back_hair(self, canvas, S, P, t, back):
        if not back and self.outfit != "F":
            self.draw_backpack(canvas, S, P, t, back=False)

    def draw_backpack(self, canvas, S, P, t, back):
        y0, y1 = S["sh_y"] + 2, S["hip_y"] - 10
        if back:
            bp = rrect(-44, y0 + 4, 88, y1 - y0, 22)
            cel(canvas, bp, "#d9a521", lw=3)
            pocket = rrect(-32, y0 + 62, 64, 52, 14)
            cel(canvas, pocket, "#c99418", lw=2.6, rim=False)
            flag_ro(canvas, -14, y0 + 30, 28, 18)
            canvas.drawLine(-30, y0 + 64, 30, y0 + 64, stroke("#8a5e10", 2))
            return
        s = math.sin(t * 90 * D2R)
        if abs(s) < 0.2:
            # only edges peek out behind the shoulders
            bp = rrect(-50, y0 + 6, 100, y1 - y0 - 4, 22)
            cel(canvas, bp, "#d9a521", lw=3)
        else:
            bx = -s * 48
            bp = rrect(bx - 30, y0 + 6, 60, y1 - y0 - 2, 18)
            cel(canvas, bp, "#d9a521", lw=3)
            if abs(s) > 0.8:
                flag_ro(canvas, bx - (14 if s > 0 else 2) - 6 * s, y0 + 40, 16, 12)

    def draw_torso(self, canvas, S, P, t, back):
        if self.outfit == "A":
            path, (y0, y1, tw, bw) = self.torso_path(S, t, 52, 50, 0.75, flare=6)
            cel(canvas, path, "#d63a2f", lw=3.2, sdist=22)
            canvas.save()
            canvas.clipPath(path, doAntiAlias=True)
            for k in range(1, 5):   # puffer quilting
                yy = y0 + k * (y1 - y0) / 5
                pq = skia.Path()
                pq.moveTo(-tw - 5, yy)
                pq.quadTo(0, yy + 6, tw + 5, yy)
                canvas.drawPath(pq, stroke("#a8231d", 2.4))
                canvas.drawPath(shifted(pq, 0, -4), stroke("#f06a5c", 2, 120))
            if not back:
                zx, _ = az_x(0, t, tw)
                canvas.drawLine(zx, y0 + 4, zx, y1, stroke("#7a1712", 3.4))
                canvas.drawLine(zx, y0 + 4, zx, y1, stroke("#e0ddd6", 1.2))
                canvas.drawRect(skia.Rect(zx - 3, y0 + 52, zx + 3, y0 + 62), fill("#cfcac0"))
            canvas.drawRect(skia.Rect(-tw - 5, y1 - 12, tw + 5, y1 + 2), fill("#b52b22"))
            canvas.restore()
            canvas.drawPath(path, stroke(LINE, 3.2))
            if back:
                self.draw_backpack(canvas, S, P, t, back=True)
            return
        if self.outfit == "F":   # factory: small white coat over the travel outfit
            path, (y0, y1, tw, bw) = self.torso_path(S, t, 50, 50, 0.72, flare=10)
            c_ = math.sqrt(math.cos(t * 90 * D2R) ** 2 + (0.72 * math.sin(t * 90 * D2R)) ** 2)
            path = union(path, catmull([(-50 * c_, y1 - 30), (50 * c_, y1 - 30), (54 * c_, y1 + 36), (0, y1 + 39),
                                        (-54 * c_, y1 + 36)], tension=0.3))
            cel(canvas, path, "#fbfbf8", lw=3.2, sdist=20, shadow="#d6dbe2")
            if not back:
                cx, _ = az_x(0, t, tw)
                canvas.save(); canvas.clipPath(path, doAntiAlias=True)
                v = poly([(cx - 16, y0 - 6), (cx, y0 + 46), (cx + 16, y0 - 6)])
                cel(canvas, v, "#a9dc8e", lw=2.2, rim=False)
                canvas.drawLine(cx, y0 + 46, cx, y1 + 36, stroke("#c9ced6", 2))
                for k in range(2):
                    canvas.drawCircle(cx + 4, y0 + 66 + k * 34, 2.6, fill("#d0d4da"))
                canvas.restore()
            return
        # Outfit B: T-shirt + shorts (shorts drawn on legs; waistband here)
        path, (y0, y1, tw, bw) = self.torso_path(S, t, 46, 42, 0.7)
        cel(canvas, path, "#a9dc8e", lw=3.2, sdist=20)
        if not back:
            sx, sc = az_x(28, t, tw * 0.95)
            if sc > 0.2:
                self.star(canvas, sx, y0 + 46, 9 * (0.5 + 0.5 * sc), "#f6c720")
            # collar
            cx, _ = az_x(0, t, tw)
            canvas.save(); canvas.clipPath(path, doAntiAlias=True)
            canvas.drawArc(skia.Rect(cx - 14, y0 - 12, cx + 14, y0 + 8), 20, 140, False, stroke("#7fb86a", 4))
            canvas.restore()
            # backpack straps
            for az in (-62, 62):
                x, c = az_x(az, t, tw)
                if c > 0.1:
                    st = capsule(x, y0 - 2, x + (4 if az > 0 else -4), y0 + 80, 5.5)
                    cel(canvas, st, "#c08f16", lw=2.2, rim=False)
        else:
            self.draw_backpack(canvas, S, P, t, back=True)

    def star(self, canvas, x, y, r, color):
        pts = []
        for i in range(10):
            a = -math.pi / 2 + i * math.pi / 5
            rr = r if i % 2 == 0 else r * 0.45
            pts.append((x + math.cos(a) * rr, y + math.sin(a) * rr))
        p = poly(pts)
        canvas.drawPath(p, fill(color))
        canvas.drawPath(p, stroke(darker(color, 0.4), 1.4))

    def draw_leg_parts(self, canvas, x0, y0, kx, ky, fx, fy, t, side, dim):
        r = 15
        if self.outfit == "A":
            jeans = darker("#2f4c7e", dim)
            cel(canvas, capsule(kx, ky, fx, fy - 18, r * 1.0, r * 0.95), jeans, lw=2.6)
            cel(canvas, capsule(x0, y0, kx, ky, r * 1.15, r * 1.0), jeans, lw=2.6)
            canvas.drawLine(kx - 4, ky + 20, kx - 2, fy - 30, stroke("#5b77a8", 1.4, 150))
            self.draw_shoe(canvas, fx, fy, t, side, dim, color="#7a4a26", sole="#3d2414", boot=22)
            return
        skin = darker(self.skin, dim)
        cel(canvas, capsule(kx, ky, fx, fy - 14, r * 0.78, r * 0.68), skin, lw=2.6)
        cel(canvas, capsule(x0, y0, kx, ky, r * 0.95, r * 0.8), skin, lw=2.6)
        # beige knee-length shorts
        sk = 0.86
        sx_, sy_ = x0 + (kx - x0) * sk, y0 + (ky - y0) * sk
        cel(canvas, capsule(x0, y0 - 8, sx_, sy_, r * 1.45, r * 1.32), darker("#d8c49b", dim), lw=2.6)
        # white sock
        canvas.drawPath(rrect(fx - 10, fy - 26, 20, 12, 4), fill(darker("#f4f1ea", dim)))
        self.draw_shoe(canvas, fx, fy, t, side, dim, color="#fbfaf6", sole="#d2cdc4", lace="#d8322a")

    def draw_neck(self, canvas, S, P, t):
        super().draw_neck(canvas, S, P, t)

    def draw_accessory_over(self, canvas, S, P, t, back):
        if self.outfit == "A":
            # grey scarf
            y = S["neck_y"] + 6
            sc = rrect(-30, y - 8, 60, 22, 11)
            cel(canvas, sc, "#9a9ea8", lw=2.8, rim=False)
            if not back:
                ex, _ = az_x(-30, t, 26)
                tail = rrect(ex - 9, y + 6, 18, 56, 6)
                cel(canvas, tail, "#8d919b", lw=2.6, rim=False)
                for k in range(3):
                    canvas.drawLine(ex - 9, y + 52 + k * 0, ex + 9, y + 52, stroke("#6f737d", 1.5))
                for k in range(-2, 3):
                    canvas.drawLine(ex + k * 3.5, y + 62, ex + k * 3.5, y + 70, stroke("#8d919b", 2.4))

    # ---------------- head
    def draw_freckles(self, canvas, nx, cy, t):
        sx = math.sin(t * 90 * D2R)
        for dx, dy in ((-11, 20), (-7, 24), (-14, 25), (10, 20), (14, 25), (7, 25)):
            canvas.drawCircle(nx + dx * (1 - 0.4 * abs(sx)) + sx * 5, cy + dy - 4, 1.4, fill("#c98a62", 200))

    def draw_hair(self, canvas, S, P, t, Rx, Ry, cy, back):
        if self.outfit == "A":
            self.draw_hat(canvas, S, P, t, Rx, Ry, cy, back)
            return
        if self.outfit == "F":
            self.draw_cap(canvas, S, P, t, Rx, Ry, cy, back)
            return
        hp = self.hair_shape(S, t, Rx, Ry, cy, back)
        # messy bumps on the outline
        R = Rx + 5
        bumps = []
        for az, dy in ((-75, 0), (-40, -12), (-5, -18), (30, -14), (65, -4)):
            x, c = az_x(az, t, R * 0.92)
            if c > -0.7:
                bumps.append(ellipse(x, cy - Ry * 0.62 + dy, 13, 11))
        hp = union(hp, *[inter(b, region_above([(-200, cy - 10), (200, cy - 10)])) for b in bumps])
        # stubborn tuft on top
        tx, _ = az_x(12, t, 10)
        tuft = catmull([(tx - 8, cy - Ry - 2), (tx - 2, cy - Ry - 22), (tx + 10, cy - Ry - 30),
                        (tx + 4, cy - Ry - 16), (tx + 9, cy - Ry - 4)], tension=0.5)
        hp = union(hp, tuft)
        cel(canvas, hp, self.hair, lw=3, sdist=12, rimcol="#ffd9a0")
        # strands + shine
        sx, _ = az_x(-20, t, Rx * 0.7)
        canvas.drawArc(skia.Rect(sx - 22, cy - Ry + 4, sx + 18, cy - Ry + 30), 200, 70, False,
                       stroke("#b77a4a", 4, 150))

    def draw_cap(self, canvas, S, P, t, Rx, Ry, cy, back):
        """white hygiene cap (boneta) over the hair; a bit of fringe shows."""
        if not back:
            fr = []
            for az in (-55, -30, -5, 20, 45):
                x, c = az_x(az, t, Rx)
                if c > 0.2:
                    fr.append(ellipse(x, cy - 24, 9, 8))
            if fr:
                cel(canvas, union(*fr), self.hair, lw=2.4, rim=False)
        R = Rx + 8
        cap = union(inter(ellipse(0, cy - 14, R, Ry * 1.0), region_above([(-200, cy - 26), (200, cy - 26)])),
                    ellipse(0, cy - Ry - 4, R * 0.9, 22))
        cel(canvas, cap, "#fcfcfa", lw=2.8, sdist=10, shadow="#d9dde3")
        canvas.save(); canvas.clipPath(cap, doAntiAlias=True)
        for k in range(-9, 10):
            canvas.drawLine(k * 9, cy - 110, k * 9 + 18, cy - 20, stroke("#e3e6ea", 1))
        canvas.restore()
        band = inter(ellipse(0, cy - 14, R + 1, Ry), rrect(-200, cy - 34, 400, 9, 0))
        flat(canvas, band, "#eef0f2", lw=2)

    def draw_leg_parts_F(self):
        pass

    def draw_hat(self, canvas, S, P, t, Rx, Ry, cy, back):
        # a bit of fringe under the hat
        if not back:
            fr = []
            for az in (-60, -35, -10, 15, 40, 62):
                x, c = az_x(az, t, Rx)
                if c > 0.1:
                    fr.append(ellipse(x, cy - 22, 10, 9))
            if fr:
                cel(canvas, union(*fr), self.hair, lw=2.6, rim=False)
        R = Rx + 7
        dome = inter(ellipse(0, cy - 14, R, Ry * 1.02), region_above([(-200, cy - 22), (200, cy - 22)]))
        cel(canvas, dome, "#22386e", lw=3, sdist=14)
        canvas.save()
        canvas.clipPath(dome, doAntiAlias=True)
        for az in range(-150, 151, 20):  # knit ribs
            x, c = az_x(az, t, R)
            if c > 0:
                canvas.drawLine(x, cy - 24, x * 0.5, cy - Ry - 10, stroke("#1a2c58", 2.2))
        canvas.restore()
        band = rrect(-R - 1, cy - 34, 2 * R + 2, 18, 8)
        cel(canvas, band, "#2b4686", lw=2.8, rim=False)
        for az in range(-90, 91, 12):
            x, c = az_x(az, t, R)
            if c > 0:
                canvas.drawLine(x, cy - 32, x, cy - 18, stroke("#1a2c58", 1.6))
        # white pompom
        px, _ = az_x(0, t, 4)
        pom = union(*[ellipse(px + math.cos(a) * 8, cy - Ry - 22 + math.sin(a) * 8, 12, 12) for a in
                      [i * math.pi / 3 for i in range(6)]])
        cel(canvas, pom, "#fbfbf7", lw=2.6, sdist=6)


# =====================================================================================
class Kofi(Child):
    name = "Kofi"
    skin = "#7a4a30"
    skin_shadow = "#55301e"
    eye_iris = "#3b2115"
    hair = "#1b1210"

    def __init__(self, outfit="casual"):
        super().__init__()
        self.outfit = outfit
        self.total = 520

    def skeleton(self, P):
        S = super().skeleton(P)
        for k in ("hip_y", "sh_y", "neck_y", "head_cy"):
            S[k] = S[k] * 1.04
        S["th"] *= 1.05
        S["sn"] *= 1.05
        return S

    def sleeve(self):
        return ("#e9c227", 0.45) if self.outfit == "school" else ("#f28b2c", 0.42)

    def draw_torso(self, canvas, S, P, t, back):
        if self.outfit == "school":
            path, (y0, y1, tw, bw) = self.torso_path(S, t, 47, 42, 0.7)
            cel(canvas, path, "#e9c227", lw=3.2, sdist=20)
            if not back:
                cx, _ = az_x(0, t, tw)
                col = catmull([(cx - 18, y0 - 6), (cx, y0 + 14), (cx + 18, y0 - 6), (cx, y0 + 2)])
                canvas.save(); canvas.clipPath(union(path, rrect(-24, y0 - 20, 48, 30, 8)), doAntiAlias=True)
                cel(canvas, col, "#f2d24a", lw=2.4, rim=False)
                canvas.restore()
                for k in range(3):
                    canvas.drawCircle(cx, y0 + 30 + k * 26, 2.6, fill("#8a6a10"))
                canvas.drawLine(cx, y0 + 14, cx, y1, stroke("#b89414", 1.6))
                px, pc = az_x(30, t, tw)
                if pc > 0.2:
                    canvas.drawPath(rrect(px - 11 * pc, y0 + 30, 22 * pc, 18, 3), stroke("#b89414", 1.8))
            return
        path, (y0, y1, tw, bw) = self.torso_path(S, t, 47, 42, 0.7)
        cel(canvas, path, "#f6f1e6", lw=3.2, sdist=20)
        canvas.save()
        canvas.clipPath(path, doAntiAlias=True)
        for k in range(8):
            yy = y0 - 4 + k * 18
            canvas.drawRect(skia.Rect(-80, yy, 80, yy + 9), fill("#f28b2c"))
        canvas.restore()
        canvas.drawPath(path, stroke(LINE, 3.2))
        if not back:
            cx, _ = az_x(0, t, tw)
            canvas.save(); canvas.clipPath(path, doAntiAlias=True)
            canvas.drawArc(skia.Rect(cx - 14, y0 - 12, cx + 14, y0 + 8), 20, 140, False, stroke("#d06e1c", 4))
            canvas.restore()

    def draw_leg_parts(self, canvas, x0, y0, kx, ky, fx, fy, t, side, dim):
        r = 15
        skin = darker(self.skin, dim)
        cel(canvas, capsule(kx, ky, fx, fy - 10, r * 0.78, r * 0.68), skin, lw=2.6)
        cel(canvas, capsule(x0, y0, kx, ky, r * 0.95, r * 0.8), skin, lw=2.6)
        col = "#6b4426" if self.outfit == "school" else "#26335e"
        sk = 0.78
        sx_, sy_ = x0 + (kx - x0) * sk, y0 + (ky - y0) * sk
        cel(canvas, capsule(x0, y0 - 8, sx_, sy_, r * 1.45, r * 1.32), darker(col, dim), lw=2.6)
        if self.outfit == "school":
            canvas.drawPath(rrect(fx - 10, fy - 24, 20, 10, 4), fill(darker("#f4f1ea", dim)))
            self.draw_shoe(canvas, fx, fy, t, side, dim, color="#2a1d18", sole="#141010")
        else:
            self.draw_sandal(canvas, fx, fy, t, side, dim)

    def draw_sandal(self, canvas, fx, fy, t, side, dim):
        fwd = math.sin(t * 90 * D2R)
        L = 32
        toe = fwd * L * 0.9 + (-1 if side == "L" else 1) * (1 - abs(fwd)) * 6
        foot = union(capsule(fx - fwd * 10, fy - 9, fx + toe, fy - 8, 10, 9), ellipse(fx, fy - 10, 11, 10))
        cel(canvas, foot, darker(self.skin, dim), lw=2.4)
        sole = rrect(fx - 14 + min(0, toe) - fwd * 8, fy - 5, 28 + abs(toe), 6, 3)
        flat(canvas, sole, darker("#2f6fc4", dim), lw=2)
        canvas.drawLine(fx - 9, fy - 14, fx + 9 + toe * 0.3, fy - 12, stroke(darker("#2f6fc4", dim), 5))

    def draw_hair(self, canvas, S, P, t, Rx, Ry, cy, back):
        R = Rx + 3
        skull = ellipse(0, cy - 8, R, Ry * 0.96)
        if back:
            hp = inter(skull, region_above([(-200, cy + 20), (200, cy + 20)]))
        else:
            pts = []
            for az, y in ((-100, cy - 4), (-80, cy - 14), (-45, cy - 28), (0, cy - 32), (45, cy - 28),
                          (80, cy - 14), (100, cy - 4)):
                x, c = az_x(az, t, R)
                if c < 0:
                    if abs(t) >= 0.8:
                        continue
                    x = R * (1 if x > 0 else -1)
                pts.append((x, y))
            pts.sort(key=lambda p: p[0])
            hp = union(inter(skull, region_above(pts)), self.back_of_head(t, R, cy, 18))
        cel(canvas, hp, self.hair, lw=2.6, sdist=8, rimcol="#7a6a60")
        textured(canvas, hp, freq=0.35, octaves=2, seed=4, alpha=0.35)


# =====================================================================================
class Sofia(Child):
    name = "Sofia"
    skin = "#d9a27a"
    skin_shadow = "#b07552"
    eye_iris = "#4a2a17"
    hair = "#3d2214"

    def __init__(self, shoes="boots"):
        super().__init__()
        self.shoes = shoes

    def sleeve(self):
        return "#f7cf2e", 0.36

    def draw_back_hair(self, canvas, S, P, t, back):
        # thick braid hanging behind (visible beside neck in 3/4, fully from the back)
        cy = S["head_cy"]
        sx = -math.sin(t * 90 * D2R) * 30
        if back:
            return
        if abs(t) > 0.25:
            self.draw_braid(canvas, sx * 1.2, cy + 30, sx * 1.25 + (8 if t < 0 else -8), cy + 150)

    def draw_braid(self, canvas, x0, y0, x1, y1):
        n = 6
        for i in range(n):
            f = i / n
            x = x0 + (x1 - x0) * f
            y = y0 + (y1 - y0) * f
            seg = ellipse(x + (4 if i % 2 else -4), y + 10, 13 - i * 0.8, 15)
            cel(canvas, seg, self.hair, lw=2.4, sdist=6, rimcol="#c08a60")
        canvas.drawPath(rrect(x1 - 6, y1 + 2, 12, 8, 3), fill("#d8322a"))
        tip = catmull([(x1 - 6, y1 + 10), (x1, y1 + 30), (x1 + 6, y1 + 10)])
        cel(canvas, tip, self.hair, lw=2.2, rim=False)

    def draw_torso(self, canvas, S, P, t, back):
        path, (y0, y1, tw, bw) = self.torso_path(S, t, 43, 40, 0.7)
        cel(canvas, path, "#f7cf2e", lw=3.2, sdist=18)
        # light denim overall bib
        canvas.save()
        canvas.clipPath(path, doAntiAlias=True)
        cx, _ = az_x(0, t, tw)
        bl, _ = az_x(-42, t, tw)
        br, _ = az_x(42, t, tw)
        bib = rrect(bl, y0 + 40, br - bl, 120, 8)
        if back:
            bib = rrect(-30, y0 + 70, 60, 120, 6)
        waist = y0 + 0.62 * (y1 - y0)   # the trouser part of the overalls wraps all the way round
        cel(canvas, union(bib, rrect(-120, waist, 240, (y1 - waist) + 40, 2)), "#86b4dc", lw=2.6, rim=False)
        for az in (-40, 40):
            x, c = az_x(az, t, tw)
            if c > 0 or back:
                canvas.drawLine(x * 0.95, y0 - 4, x * 0.7, y0 + 46, stroke("#86b4dc", 10))
                canvas.drawLine(x * 0.95, y0 - 4, x * 0.7, y0 + 46, stroke("#5f8fbd", 1.5))
                canvas.drawCircle(x * 0.7, y0 + 46, 4, fill("#e3e0d6"))
        if not back:
            canvas.drawPath(rrect(cx - 12, y0 + 62, 24, 18, 3), stroke("#5f8fbd", 2))
        canvas.restore()
        canvas.drawPath(path, stroke(LINE, 3.2))
        if back:
            cy = S["head_cy"]
            self.draw_braid(canvas, 0, cy + 22, 2, cy + 150)

    def draw_leg_parts(self, canvas, x0, y0, kx, ky, fx, fy, t, side, dim):
        r = 14
        skin = darker(self.skin, dim)
        cel(canvas, capsule(kx, ky, fx, fy - 12, r * 0.78, r * 0.68), skin, lw=2.6)
        cel(canvas, capsule(x0, y0, kx, ky, r * 0.95, r * 0.8), skin, lw=2.6)
        sk = 0.42
        sx_, sy_ = x0 + (kx - x0) * sk, y0 + (ky - y0) * sk
        cel(canvas, capsule(x0, y0 - 8, sx_, sy_, r * 1.5, r * 1.4), darker("#86b4dc", dim), lw=2.6)
        canvas.drawLine(sx_ - 18, sy_ + 4, sx_ + 18, sy_ + 4, stroke("#cfe2f2", 2.4))
        if self.shoes == "boots":
            self.draw_shoe(canvas, fx, fy, t, side, dim, color="#3f9a4a", sole="#2a6a32", boot=46)
        else:
            canvas.drawPath(rrect(fx - 10, fy - 24, 20, 10, 4), fill(darker("#f4f1ea", dim)))
            self.draw_shoe(canvas, fx, fy, t, side, dim, color="#d8322a", sole="#f2efe8", lace="#ffffff")

    def draw_hair(self, canvas, S, P, t, Rx, Ry, cy, back):
        R = Rx + 5
        skull = ellipse(0, cy - 8, R, Ry * 0.98)
        if back:
            hp = inter(skull, region_above([(-200, cy + 26), (200, cy + 26)]))
            cel(canvas, hp, self.hair, lw=3, sdist=12, rimcol="#c08a60")
            return
        # hair pulled back with a side part: forehead visible, smooth top
        pts = []
        for az, y in ((-100, cy + 10), (-82, cy - 6), (-55, cy - 26), (-20, cy - 34), (10, cy - 36), (45, cy - 30),
                      (78, cy - 10), (100, cy + 10)):
            x, c = az_x(az, t, R)
            if c < 0:
                if abs(t) >= 0.8:
                    continue
                x = R * (1 if x > 0 else -1)
            pts.append((x, y))
        pts.sort(key=lambda p: p[0])
        hp = union(inter(skull, region_above(pts)), self.back_of_head(t, R, cy, 30))
        cel(canvas, hp, self.hair, lw=3, sdist=12, rimcol="#c08a60")
        canvas.save(); canvas.clipPath(hp, doAntiAlias=True)
        for az in (-50, -20, 15, 45):
            x, c = az_x(az, t, Rx)
            if c > 0.1:
                p = skia.Path()
                p.moveTo(x * 0.4, cy - Ry + 2)
                p.quadTo(x * 0.9, cy - 34, x, cy - 20)
                canvas.drawPath(p, stroke(darker(self.hair, 0.35), 1.8))
        canvas.restore()
        sx, _ = az_x(-25, t, Rx * 0.7)
        canvas.drawArc(skia.Rect(sx - 22, cy - Ry + 2, sx + 22, cy - Ry + 30), 200, 70, False,
                       stroke("#8a5a3a", 4, 160))
        # red hair clip at the side part
        cx_, cc = az_x(55, t, Rx * 0.98)
        if cc > 0.05:
            clip = rrect(cx_ - 9 * cc, cy - 30, 18 * cc + 2, 8, 3)
            flat(canvas, clip, "#d8322a", lw=1.8)
        if abs(t) <= 0.25:  # braid visible over the shoulder from the front
            self.draw_braid(canvas, -R * 0.8, cy + 32, -R * 0.75, cy + 140)


# =====================================================================================
class Pedro(Puppet):
    name = "Pedro"

    def skeleton(self, P):
        S = super().skeleton(P)
        S["shR"] = 74
        S["hipR"] = 30
        return S
    adult = True
    skin = "#c58a62"
    skin_shadow = "#9a6040"
    eye_iris = "#3a2214"
    hair = "#a8a6a2"

    def sleeve(self):
        return "#a9c8e6", 1.4   # long sleeves, rolled up below the elbow

    def cuff(self, canvas, x, y, ang, r, color):
        dx, dy = math.sin(ang), math.cos(ang)
        band = capsule(x - dx * 9, y - dy * 9, x + dx * 1, y + dy * 1, r + 0.5, r + 0.5)
        cel(canvas, band, lighter(color, 0.15), lw=2.6, rim=False)

    def draw_torso(self, canvas, S, P, t, back):
        path, (y0, y1, tw, bw) = self.torso_path(S, t, 80, 76, 0.72)
        cel(canvas, path, "#a9c8e6", lw=3.2, sdist=26)
        canvas.save()
        canvas.clipPath(union(path, rrect(-34, y0 - 26, 68, 40, 10)), doAntiAlias=True)
        if not back:
            cx, _ = az_x(0, t, tw)
            col = catmull([(cx - 24, y0 - 8), (cx - 2, y0 + 22), (cx + 24, y0 - 8), (cx, y0 + 4)])
            cel(canvas, col, "#c4dbef", lw=2.4, rim=False)
            for k in range(5):
                canvas.drawCircle(cx, y0 + 34 + k * 36, 3, fill("#e9eef4"))
                canvas.drawCircle(cx, y0 + 34 + k * 36, 3, stroke("#6c8aa8", 1))
            canvas.drawLine(cx + 5, y0 + 22, cx + 5, y1 - 10, stroke("#7f9fc0", 1.6))
            px, pc = az_x(-32, t, tw)
            if pc > 0.2:
                canvas.drawPath(rrect(px - 14 * pc, y0 + 52, 28 * pc, 26, 3), stroke("#7f9fc0", 2))
        canvas.restore()
        # belt
        canvas.save()
        canvas.clipPath(path, doAntiAlias=True)
        canvas.drawRect(skia.Rect(-120, y1 - 22, 120, y1 + 4), fill("#5d3c22"))
        canvas.restore()
        canvas.drawPath(path, stroke(LINE, 3.2))

    def draw_leg_parts(self, canvas, x0, y0, kx, ky, fx, fy, t, side, dim):
        r = 23
        tr = darker("#7a5434", dim)
        cel(canvas, capsule(kx, ky, fx, fy - 30, r * 0.95, r * 0.9), tr, lw=2.8)
        cel(canvas, capsule(x0, y0, kx, ky, r * 1.15, r * 1.0), tr, lw=2.8)
        self.draw_shoe(canvas, fx, fy, t, side, dim, color="#232323", sole="#111111", boot=58)

    def draw_moustache(self, canvas, nx, cy, t, P):
        sx = math.sin(t * 90 * D2R)
        m = catmull([(nx - 17 + sx * 4, cy + 34), (nx - 8 + sx * 4, cy + 27), (nx + sx * 4, cy + 30),
                     (nx + 8 + sx * 4, cy + 27), (nx + 17 + sx * 4, cy + 34), (nx + sx * 4, cy + 34)])
        cel(canvas, m, "#c9c7c2", lw=2.4, rim=False, sdist=4)

    def draw_head(self, canvas, S, P, t, back):
        super().draw_head(canvas, S, P, t, back)

    def draw_head_extra(self, canvas, S, P, t, Rx, Ry, cy):
        # laugh lines / wrinkles
        for az in (-45, 45):
            x, c = az_x(az, t, Rx)
            if c > 0.8:
                s = 1 if az > 0 else -1
                canvas.drawArc(skia.Rect(x - 6 + s * 4, cy + 20, x + 6 + s * 4, cy + 44), -60 if s > 0 else 120, 120,
                               False, stroke(darker(self.skin, 0.25), 1.8, 170))
                canvas.drawLine(x + s * 12, cy - 1, x + s * 17, cy - 4, stroke(darker(self.skin, 0.25), 1.5, 160))
                canvas.drawLine(x + s * 12, cy + 4, x + s * 17, cy + 5, stroke(darker(self.skin, 0.25), 1.5, 160))
        canvas.drawLine(-12 + az_x(0, t, Rx)[0], cy - 30, 12 + az_x(0, t, Rx)[0], cy - 31,
                        stroke(darker(self.skin, 0.2), 1.4, 120))

    def draw_hair(self, canvas, S, P, t, Rx, Ry, cy, back):
        # grey hair at the sides under the hat + toquilla straw hat
        R = Rx + 3
        # short grey hair: soft tufts above the ears + at the nape, under the hat
        tufts = []
        for az in (-84, 84):
            x, cc = az_x(az, t, R)
            if cc > -0.35 or back:
                sgn = 1 if x > 0 else -1
                tufts.append(ellipse(x - sgn * 5, cy - 12, 10, 15))
        if back or abs(t) > 0.3:
            s = 1 if t > 0 else -1
            nx_, _ = az_x(-180 if not back else 0, t, R)
            tufts.append(ellipse(nx_ * 0.9 if not back else 0, cy - 10, 26 if back else 16, 16))
        if tufts:
            band = inter(union(*tufts), ellipse(0, cy - 6, R, Ry * 0.98))
            if not back:
                band = diff(band, face_window(t, Rx, Ry, cy, cy - 30, half_angle=76))
            cel(canvas, band, self.hair, lw=2.4, rim=False, sdist=5)
        # hat
        brim_y = cy - 26
        crown = catmull([(-R * 0.82, brim_y), (-R * 0.86, brim_y - 46), (-R * 0.3, brim_y - 60), (0, brim_y - 52),
                         (R * 0.3, brim_y - 60), (R * 0.86, brim_y - 46), (R * 0.82, brim_y)])
        brim = ellipse(0, brim_y, R * 1.75, 15)
        cel(canvas, brim, "#e6cf94", lw=3, sdist=8, rimcol="#fff3cc")
        canvas.save()
        canvas.clipPath(brim, doAntiAlias=True)
        textured(canvas, brim, freq=0.25, octaves=2, seed=7, alpha=0.25)
        canvas.restore()
        cel(canvas, crown, "#ead59c", lw=3, sdist=10, rimcol="#fff3cc")
        textured(canvas, crown, freq=0.25, octaves=2, seed=8, alpha=0.25)
        band = inter(crown, rrect(-200, brim_y - 16, 400, 13, 0))
        flat(canvas, band, "#2c2420")
        canvas.drawPath(crown, stroke(LINE, 3))


# =====================================================================================
class Marie(Puppet):
    name = "Marie"
    adult = True
    skin = "#f6d8c4"
    eye_iris = "#4f8a4a"     # green
    hair = "#a8471f"         # auburn / copper

    def sleeve(self):
        return "#fbfbf8", 1.85

    def gloves(self):
        return "#9fd0ee" if getattr(self, "gloved", False) else None

    def cuff(self, canvas, x, y, ang, r, color):
        canvas.drawCircle(x, y, r * 0.98, fill(darker(color, 0.06)))

    def draw_torso(self, canvas, S, P, t, back):
        path, (y0, y1, tw, bw) = self.torso_path(S, t, 62, 60, 0.7, flare=6)
        skirt_y = S["hip_y"] + 175
        c_ = math.sqrt(math.cos(t * 90 * D2R) ** 2 + (0.7 * math.sin(t * 90 * D2R)) ** 2)
        skirt = poly([(-60 * c_, y1 - 30), (60 * c_, y1 - 30), (70 * c_, skirt_y), (-70 * c_, skirt_y)])
        path = union(path, catmull([(-62 * c_, y1 - 40), (62 * c_, y1 - 40), (72 * c_, skirt_y), (0, skirt_y + 4), (-72 * c_, skirt_y)], tension=0.3))
        cel(canvas, path, "#fbfbf8", lw=3.2, sdist=24, shadow="#d6dbe2")
        canvas.save()
        canvas.clipPath(path, doAntiAlias=True)
        if not back:
            cx, _ = az_x(0, t, tw)
            # lapels and opening, light top underneath
            v = poly([(cx - 26, y0 - 6), (cx, y0 + 70), (cx + 26, y0 - 6)])
            cel(canvas, v, "#7fa6c7", lw=2.4, rim=False)
            for s in (-1, 1):
                lap = poly([(cx + s * 26, y0 - 6), (cx + s * 4, y0 + 74), (cx + s * 30, y0 + 40)])
                cel(canvas, lap, "#f1f2ef", lw=2.4, rim=False, shadow="#d6dbe2")
            canvas.drawLine(cx, y0 + 74, cx, y1 + 30, stroke("#c9ced6", 2))
            for k in range(3):
                canvas.drawCircle(cx + 5, y0 + 100 + k * 40, 3, fill("#d0d4da"))
            # chest pocket with a cocoa-pod icon (no brand)
            px, pc = az_x(32, t, tw)
            if pc > 0.25:
                pk = rrect(px - 15 * pc, y0 + 48, 30 * pc, 28, 3)
                canvas.drawPath(pk, stroke("#c9ced6", 2))
                pod = ellipse(px, y0 + 61, 4.5 * pc, 9)
                canvas.drawPath(pod, fill("#6b3a1e"))
                canvas.drawLine(px, y0 + 53, px, y0 + 69, stroke("#a8673a", 1.2))
        canvas.restore()
        canvas.drawPath(path, stroke(LINE, 3.2))

    def draw_leg_parts(self, canvas, x0, y0, kx, ky, fx, fy, t, side, dim):
        r = 17
        tr = darker("#3d4a63", dim)
        cel(canvas, capsule(kx, ky, fx, fy - 18, r * 0.9, r * 0.8), tr, lw=2.8)
        cel(canvas, capsule(x0, y0, kx, ky, r * 1.05, r * 0.92), tr, lw=2.8)
        self.draw_shoe(canvas, fx, fy, t, side, dim, color="#f7f7f4", sole="#cfd3d8")

    def draw_head_extra(self, canvas, S, P, t, Rx, Ry, cy):
        # round dark-framed glasses (follow the eyes)
        if abs(t) >= 0.8:
            d = 1 if t > 0 else -1
            ex = d * 0.6 * Rx
            canvas.drawOval(skia.Rect(ex - 7, cy - 8, ex + 7, cy + 18), stroke("#2a1e1c", 3.2))
            canvas.drawLine(ex - d * 7, cy + 2, -d * 0.05 * Rx, cy + 6, stroke("#2a1e1c", 2.6))
            return
        pos = []
        for side in (-1, 1):
            x, c = self.eye_x(t, Rx, side)
            gw = 14 * (0.45 + 0.55 * c)
            pos.append((x, gw))
            canvas.drawOval(skia.Rect(x - gw, cy - 8, x + gw, cy + 18), stroke("#2a1e1c", 3.2))
            canvas.drawOval(skia.Rect(x - gw * 0.7, cy - 5, x - gw * 0.15, cy + 2), blurred("#ffffff", 2, 90))
        (lx, lw_), (rx, rw_) = pos
        canvas.drawLine(lx + lw_, cy + 2, rx - rw_, cy + 2, stroke("#2a1e1c", 2.6))
        sn = math.sin(t * 90 * D2R)
        if abs(sn) > 0.15:  # temple arm toward the visible ear
            side = -1 if sn > 0 else 1
            x, gw = pos[0] if side < 0 else pos[1]
            ex, _ = az_x(92 * side, t, Rx)
            canvas.drawLine(x + side * gw, cy + 2, ex, cy + 6, stroke("#2a1e1c", 2.6))

    def draw_hair(self, canvas, S, P, t, Rx, Ry, cy, back):
        R = Rx + 7
        # auburn bob: chin-length, rounded
        bob = union(ellipse(0, cy - 8, R, Ry * 1.0), rrect(-R, cy - 10, 2 * R, 52, 18))
        if back:
            cel(canvas, bob, self.hair, lw=3, sdist=12, rimcol="#ffb37a")
        else:
            bob = diff(bob, face_window(t, Rx, Ry, cy, cy - 16, half_angle=74))
            fx, _ = az_x(0, t, Rx)
            cel(canvas, bob, self.hair, lw=3, sdist=12, rimcol="#ffb37a")
            # side-swept fringe
            fr = catmull([(fx - Rx * 0.85, cy - 18), (fx - Rx * 0.5, cy - 38), (fx + Rx * 0.2, cy - 40),
                          (fx + Rx * 0.85, cy - 20), (fx + Rx * 0.3, cy - 26), (fx - Rx * 0.3, cy - 20)])
            cel(canvas, inter(fr, ellipse(0, cy - 8, R, Ry)), self.hair, lw=2.6, sdist=8, rimcol="#ffb37a")
        # white hairnet cap on top
        cap = inter(ellipse(0, cy - 12, R + 2, Ry * 0.98), region_above([(-200, cy - 34), (200, cy - 30)]))
        cel(canvas, cap, "#fcfcfa", lw=2.8, sdist=8, shadow="#d9dde3")
        canvas.save()
        canvas.clipPath(cap, doAntiAlias=True)
        for k in range(-8, 9):
            canvas.drawLine(k * 9, cy - 80, k * 9 + 20, cy - 20, stroke("#e3e6ea", 1))
        canvas.restore()
        band = inter(ellipse(0, cy - 12, R + 3, Ry), rrect(-200, cy - 38, 400, 8, 0))
        flat(canvas, band, "#eef0f2", lw=2)


CHARACTERS = {"Andrei": Andrei, "Kofi": Kofi, "Sofia": Sofia, "Pedro": Pedro, "Marie": Marie}


# =====================================================================================
class Extra(Puppet):
    """Background people (markets, streets, school, factory): same rig, everyday modern clothes."""
    def __init__(self, seed=0, adult=True, palette="ghana", outfit=None):
        import random as _r
        rnd = _r.Random(seed)
        self.adult = adult
        skins = {"ghana": ["#5a3424", "#6e4230", "#7a4a30", "#8a5a3a", "#4a2a1c"],
                 "ecuador": ["#c58a62", "#b07552", "#d9a27a", "#a8704a"],
                 "romania": ["#f6cfb0", "#f2c6a4", "#e8b896", "#f8d8c0"],
                 "belgium": ["#f6d8c4", "#e8c0a0", "#c58a62", "#7a4a30", "#f2c6a4"]}[palette]
        hairs = {"ghana": ["#1b1210", "#2a1a14"], "ecuador": ["#1b1210", "#3d2214", "#2a1a14"],
                 "romania": ["#6e3d1f", "#3d2214", "#c89a5a", "#1b1210", "#8a5a32"],
                 "belgium": ["#a8471f", "#3d2214", "#c89a5a", "#1b1210", "#8a8a8a"]}[palette]
        self.skin = rnd.choice(skins)
        self.skin_shadow = None
        self.hair = rnd.choice(hairs)
        self.eye_iris = "#3a2214"
        self.top = outfit[0] if outfit else rnd.choice(["#e84a3a", "#2f8ac8", "#f2c84a", "#3fa86a", "#f4efe6", "#8a4ab0",
                                                        "#f08a5a", "#4a6a8a"])
        self.bottom = outfit[1] if outfit else rnd.choice(["#26335e", "#4a4a4a", "#6b4426", "#2f4c7e", "#d8c49b"])
        self.long_hair = rnd.random() < 0.45
        self.dress = rnd.random() < 0.3 and adult
        super().__init__()
        if not adult:
            self.total = 500

    def sleeve(self):
        return self.top, 0.45

    def draw_torso(self, canvas, S, P, t, back):
        path, (y0, y1, tw, bw) = self.torso_path(S, t, 62 if self.adult else 44, 58 if self.adult else 40, 0.7,
                                                 flare=60 if self.dress else 0)
        if self.dress:
            c_ = math.sqrt(math.cos(t * 90 * D2R) ** 2 + (0.7 * math.sin(t * 90 * D2R)) ** 2)
            path = union(path, catmull([(-58 * c_, y1 - 30), (58 * c_, y1 - 30), (80 * c_, y1 + 170), (0, y1 + 175),
                                        (-80 * c_, y1 + 170)], tension=0.3))
        cel(canvas, path, self.top, lw=3, sdist=20)

    def draw_leg_parts(self, canvas, x0, y0, kx, ky, fx, fy, t, side, dim):
        r = 19 if self.adult else 16
        cel(canvas, union(capsule(kx, ky, fx, fy - 12, r * 0.85, r * 0.75), capsule(x0, y0, kx, ky, r * 1.05, r * 0.9)),
            darker(self.bottom, dim), lw=2.6)
        self.draw_shoe(canvas, fx, fy, t, side, dim, color="#3a2a24", sole="#1a1210")

    def draw_hair(self, canvas, S, P, t, Rx, Ry, cy, back):
        R = Rx + 4
        skull = ellipse(0, cy - 8, R, Ry * 0.96)
        cut = cy - 26 if not back else cy + 20
        hp = inter(skull, region_above([(-200, cut), (200, cut)]))
        if self.long_hair:
            hp = union(hp, diff(rrect(-R, cy - 20, 2 * R, 80, 20), ellipse(az_x(0, t, Rx)[0] * 0.8, cy + 12, Rx * 0.8, Ry)
                                if not back else skia.Path()))
        cel(canvas, hp, self.hair, lw=2.6, sdist=8, rim=False)
