"""2.5D cut-out character puppets.

Every character is drawn from the same parametric rig. Facial features, shoulders, hips and
clothing details sit at an azimuth on a head/body cylinder, so one `turn` value gives the
front (0), three-quarter (±0.5), side (±1) and back (|turn|>1.5 -> back) views consistently.

Local coordinates: origin on the ground between the feet, y grows downward (screen space),
so the head is at negative y. 1 unit = 1 px at scale 1.
"""
import math
import skia
from .gfx import (C, mix, darker, lighter, catmull, poly, ellipse, rrect, capsule, shifted,
                  transformed, union, inter, diff, fill, stroke, cel, flat, lin_grad, rad_grad,
                  grad_paint, blurred, LINE, textured)

D2R = math.pi / 180


class Pose(dict):
    """All animatable parameters with defaults."""
    DEFAULTS = dict(
        turn=0.0,          # -1..1 (+ facing screen right); 2 = back view
        head_turn=None,    # extra turn for the head (None = same as body)
        head_tilt=0.0,     # degrees
        head_nod=0.0,      # px vertical head offset (nods)
        lean=0.0,          # body lean degrees
        bob=0.0,           # vertical body offset (breathing / walking)
        # arms: a = shoulder angle (0 down, + outward), e = elbow bend (+ toward body/up)
        armL=(8, 10), armR=(8, 10),
        handL="open", handR="open",   # open | fist | point | hold | wave
        # legs: hip angle (+ outward / forward), knee bend
        legL=(2, 0), legR=(2, 0),
        stride=0.0,        # walking: -1..1 phase offset of legs forward/back (profile-ish)
        # face
        look=(0.0, 0.0),   # pupils offset -1..1
        blink=0.0,         # 0 open .. 1 closed
        brows=0.0,         # -1 frown .. 0 neutral .. 1 raised
        brow_tilt=0.0,     # + worried (inner up), - angry
        mouth="X",         # Rhubarb viseme A-H, X
        smile=0.4,         # -1 sad .. 0 neutral .. 1 big smile
        expr=None,         # special: "bitter", "think", "wonder", "laugh", "wink"
        blush=0.0,
    )

    def __init__(self, **kw):
        super().__init__(self.DEFAULTS)
        self.update(kw)

    def __getattr__(self, k):
        return self[k]

    def copy(self, **kw):
        p = Pose(**self)
        p.update(kw)
        return p


def az_x(az_deg, turn, R):
    """Screen x of a point at azimuth az on a cylinder of radius R, and its facing (cos)."""
    a = (az_deg + turn * 90) * D2R
    return R * math.sin(a), math.cos(a)


class Puppet:
    """Base puppet. Subclasses set dimensions, palette and clothing."""
    name = "base"
    adult = False
    skin = "#f2c6a4"
    skin_shadow = None
    eye_iris = "#7a4f2a"
    hair = "#6b3f22"
    line = LINE

    def __init__(self):
        if self.adult:
            self.Hh = 98       # head height
            self.total = 700
        else:
            self.Hh = 100
            self.total = 500
        self.skin_sh = self.skin_shadow or darker(self.skin, 0.22, "#8a3f2e")

    # ------------------------------------------------------------ skeleton
    def skeleton(self, P):
        if self.adult:
            hip_y, sh_y, neck_y, head_cy = -365, -578, -598, -650
            hipR, shR, up, fo, th, sn = 26, 64, 118, 108, 172, 168
        else:
            hip_y, sh_y, neck_y, head_cy = -214, -350, -362, -414
            hipR, shR, up, fo, th, sn = 21, 47, 70, 64, 100, 96
        return dict(hip_y=hip_y + P.bob, sh_y=sh_y + P.bob, neck_y=neck_y + P.bob,
                    head_cy=head_cy + P.bob + P.head_nod, hipR=hipR, shR=shR, up=up, fo=fo,
                    th=th, sn=sn)

    # ------------------------------------------------------------ main draw
    def draw(self, canvas, x, y, scale=1.0, pose=None, flip=False):
        P = pose if isinstance(pose, Pose) else Pose(**(pose or {}))
        canvas.save()
        canvas.translate(x, y)
        canvas.scale(-scale if flip else scale, scale)
        if P.lean:
            canvas.rotate(P.lean)
        S = self.skeleton(P)
        back = abs(P.turn) > 1.5
        t = 0.0 if back else P.turn
        if back:
            t = 0.0
        # ground shadow
        canvas.drawOval(skia.Rect(-70 if not self.adult else -90, -10, 70 if not self.adult else 90, 10),
                        blurred("#2b160c", 6, 70))
        # limb placement on the body cylinder
        sgn = -1 if back else 1
        armL_x, armL_c = az_x(-90 * sgn, t, S["shR"])
        armR_x, armR_c = az_x(90 * sgn, t, S["shR"])
        legL_x, legL_c = az_x(-90 * sgn, t, S["hipR"])
        legR_x, legR_c = az_x(90 * sgn, t, S["hipR"])
        # depth fudge: in near-front views arms are beside the body; keep both visible
        arms = [("L", armL_x, armL_c, P.armL, P.handL), ("R", armR_x, armR_c, P.armR, P.handR)]
        legs = [("L", legL_x, legL_c, P.legL), ("R", legR_x, legR_c, P.legR)]
        arms.sort(key=lambda a: a[2])
        legs.sort(key=lambda l: l[2])
        def in_front(a):
            ang = a[3]
            return ang[1] > 45 or ang[0] > 65
        far_arms = [a for a in arms if a[2] < -0.35 or not in_front(a)]
        near_arms = [a for a in arms if a[2] >= -0.35 and in_front(a)]
        if back:
            far_arms, near_arms = [], arms
        self.draw_back_hair(canvas, S, P, t, back)
        for a in far_arms:
            self.draw_arm(canvas, S, P, t, *a, far=True)
        for l in legs:
            self.draw_leg(canvas, S, P, t, *l)
        self.draw_torso(canvas, S, P, t, back)
        self.draw_neck(canvas, S, P, t)
        if back:
            for a in near_arms:
                self.draw_arm(canvas, S, P, t, *a, far=False)
        canvas.save()
        ht = t if P.head_turn is None else P.head_turn
        canvas.translate(0, S["head_cy"])
        canvas.rotate(P.head_tilt)
        canvas.translate(0, -S["head_cy"])
        self.draw_head(canvas, S, P, ht, back)
        canvas.restore()
        self.draw_accessory_over(canvas, S, P, t, back)
        if not back:
            for a in near_arms:
                self.draw_arm(canvas, S, P, t, *a, far=False)
        canvas.restore()

    def hand_pos(self, x, y, scale, pose, side="R", flip=False):
        """screen position of a hand for holding props."""
        P = pose if isinstance(pose, Pose) else Pose(**(pose or {}))
        S = self.skeleton(P)
        back = abs(P.turn) > 1.5
        t = 0.0 if back else P.turn
        az = (-90 if side == "L" else 90) * (-1 if back else 1)
        sx, _ = az_x(az, t, S["shR"])
        x0 = sx * (0.92 if abs(t) < 0.3 else 1.0)
        a, e = P.armL if side == "L" else P.armR
        _, (hx, hy), _ = self.limb_points(x0, S["sh_y"] + 10, side, a, e, S["up"], S["fo"])
        r = 14.5 if not self.adult else 16
        return x + (-hx if flip else hx) * scale, y + (hy + r * 0.5) * scale

    # ------------------------------------------------------------ limbs
    def limb_points(self, x0, y0, side, a, e, l1, l2):
        s = -1 if side == "L" else 1
        a1 = a * D2R
        ex, ey = x0 + s * math.sin(a1) * l1, y0 + math.cos(a1) * l1
        a2 = (a - e) * D2R
        hx, hy = ex + s * math.sin(a2) * l2, ey + math.cos(a2) * l2
        return (ex, ey), (hx, hy), a2

    def draw_arm(self, canvas, S, P, t, side, sx, depth, ang, hand, far=False):
        a, e = ang
        y0 = S["sh_y"] + 10
        x0 = sx * (0.92 if abs(t) < 0.3 else 1.0)
        (ex, ey), (hx, hy), a2 = self.limb_points(x0, y0, side, a, e, S["up"], S["fo"])
        r_up = 15 if not self.adult else 17
        r_lo = 13 if not self.adult else 14.5
        dim = 0.12 if (far and depth < -0.35) else 0.0
        sleeve, sleeve_len = self.sleeve()
        skin = darker(self.skin, dim)
        # whole arm as one continuous shape (no visible joints)
        arm = union(capsule(x0, y0, ex, ey, r_up, r_lo), capsule(ex, ey, hx, hy, r_lo, r_lo * 0.88))
        cel(canvas, arm, skin, shadow=self.skin_sh, lw=2.6)
        if sleeve:
            if sleeve_len >= 1.0:  # long sleeve covers forearm too
                k = min(sleeve_len - 1.0, 0.92)
                fx, fy = ex + (hx - ex) * k, ey + (hy - ey) * k
                sl = union(capsule(x0, y0, ex, ey, r_up + 4, r_lo + 4), capsule(ex, ey, fx, fy, r_lo + 4, r_lo + 3))
                cel(canvas, sl, darker(sleeve, dim), lw=2.6)
                # cloth fold at the elbow
                canvas.drawArc(skia.Rect(ex - r_lo, ey - r_lo, ex + r_lo, ey + r_lo), 200, 60, False,
                               stroke(darker(sleeve, 0.3 + dim), 1.8))
                self.cuff(canvas, fx, fy, a2, r_lo + 3, darker(sleeve, dim))
            else:
                fx, fy = x0 + (ex - x0) * sleeve_len, y0 + (ey - y0) * sleeve_len
                sl = capsule(x0 - (6 if side == "R" else -6), y0 - 6, fx, fy, r_up + 3, r_up + 6)
                cel(canvas, sl, darker(sleeve, dim), lw=2.6)
        self.draw_hand(canvas, hx, hy, a2, side, hand, darker(self.gloves() or self.skin, dim))

    def sleeve(self):
        return None, 0

    def gloves(self):
        return None

    def cuff(self, canvas, x, y, ang, r, color):
        pass

    def draw_hand(self, canvas, x, y, ang, side, kind, skin):
        s = -1 if side == "L" else 1
        r = 14.5 if not self.adult else 16
        canvas.save()
        canvas.translate(x, y)
        canvas.rotate(-(s * ang) / D2R if False else 0)
        dx, dy = s * math.sin(ang), math.cos(ang)  # direction along forearm
        if kind == "fist":
            hp = ellipse(dx * r * 0.5, dy * r * 0.5, r * 0.95, r * 0.9)
            cel(canvas, hp, skin, lw=2.4)
        elif kind == "point":
            hp = ellipse(dx * r * 0.4, dy * r * 0.4, r * 0.85, r * 0.85)
            finger = capsule(dx * r * 0.6, dy * r * 0.6, dx * r * 2.1, dy * r * 2.1, r * 0.28)
            cel(canvas, union(hp, finger), skin, lw=2.4)
        elif kind == "wave":
            # open palm with spread fingers, pointing along forearm
            palm = ellipse(dx * r * 0.6, dy * r * 0.6, r * 0.9, r * 0.9)
            parts = [palm]
            for k, off in enumerate((-0.55, -0.2, 0.15, 0.5)):
                aa = math.atan2(dy, dx) + off
                parts.append(capsule(dx * r * 0.6, dy * r * 0.6, dx * r * 0.6 + math.cos(aa) * r * 1.55,
                                     dy * r * 0.6 + math.sin(aa) * r * 1.55, r * 0.22))
            aa = math.atan2(dy, dx) + s * 1.3
            parts.append(capsule(0, 0, math.cos(aa) * r * 1.1, math.sin(aa) * r * 1.1, r * 0.25))
            cel(canvas, union(*parts), skin, lw=2.4)
        else:  # open / hold: relaxed hand, fingers together, thumb toward the body front
            ang_ = math.atan2(dy, dx)
            palm = ellipse(dx * r * 0.5, dy * r * 0.5, r * 0.78, r * 0.78)
            fing = capsule(dx * r * 0.45, dy * r * 0.45, dx * r * 1.35, dy * r * 1.35, r * 0.7, r * 0.52)
            aa = ang_ - s * 0.85
            thumb = capsule(dx * r * 0.2, dy * r * 0.2, dx * r * 0.2 + math.cos(aa) * r * 0.95,
                            dy * r * 0.2 + math.sin(aa) * r * 0.95, r * 0.3, r * 0.26)
            hp = union(palm, fing, thumb)
            cel(canvas, hp, skin, lw=2.4)
            # finger separation hints
            for k in (-0.25, 0.22):
                px, py = -dy * k * r * 1.2 * s, dx * k * r * 1.2 * s
                canvas.drawLine(dx * r * 1.0 + px, dy * r * 1.0 + py, dx * r * 1.55 + px, dy * r * 1.55 + py,
                                stroke(darker(skin, 0.35), 1.5, 160))
        canvas.restore()

    def draw_leg(self, canvas, S, P, t, side, hx, depth, ang):
        a, e = ang
        y0 = S["hip_y"]
        x0 = hx * 0.95
        # walking stride: move feet forward/back along facing direction
        sgn = 1 if side == "R" else -1
        st = P.stride * sgn
        (kx, ky), (fx, fy), _ = self.limb_points(x0, y0, side, a, -e, S["th"], S["sn"])
        fwd = math.sin(t * 90 * D2R)
        fx += st * 30 * fwd
        kx += st * 16 * fwd
        lift = max(0.0, -st) * 0
        dim = 0.1 if depth < -0.3 else 0.0
        self.draw_leg_parts(canvas, x0, y0, kx, ky, fx, fy - lift, t, side, dim)

    def draw_leg_parts(self, canvas, x0, y0, kx, ky, fx, fy, t, side, dim):
        r = 18 if not self.adult else 18
        cel(canvas, union(capsule(kx, ky, fx, fy, r * 0.82, r * 0.72), capsule(x0, y0, kx, ky, r, r * 0.85)),
            darker(self.skin, dim), lw=2.6)
        self.draw_shoe(canvas, fx, fy, t, side, dim)

    def draw_shoe(self, canvas, fx, fy, t, side, dim, color="#ffffff", sole="#d9d2c8", lace=None,
                  boot=0):
        fwd = math.sin(t * 90 * D2R)
        L = (34 if not self.adult else 42)
        r = 12 if not self.adult else 14
        toe_dx = fwd * L * 0.9 + (-1 if side == "L" else 1) * (1 - abs(fwd)) * 6
        heel_dx = -fwd * L * 0.35
        front = 1 - abs(fwd)
        hp = union(capsule(fx + heel_dx, fy - r * 0.8, fx + toe_dx, fy - r * 0.75, r, r * (0.9 + front * 0.15)),
                   ellipse(fx, fy - r * 1.0, r * 1.05, r))
        if boot:
            hp = union(hp, rrect(fx - r * 1.05, fy - r - boot, r * 2.1, boot + 4, r * 0.4))
        cel(canvas, hp, darker(color, dim), lw=2.6)
        so = inter(hp, rrect(fx - 80, fy - r * 0.45, 160, 30, 2))
        flat(canvas, so, darker(sole, dim))
        canvas.drawPath(hp, stroke(self.line, 2.6))
        if lace:
            for k in range(2):
                yy = fy - r * 1.45 + k * 5
                canvas.drawLine(fx + toe_dx * 0.25 - 6, yy, fx + toe_dx * 0.25 + 6, yy + 2, stroke(lace, 2.6))

    # ------------------------------------------------------------ torso
    def torso_path(self, S, t, top_w, bot_w, depth_ratio=0.62, flare=0):
        y0, y1 = S["sh_y"] - 4, S["hip_y"] + 14 + flare * 0.3
        c = math.cos(t * 90 * D2R)
        s = math.sin(t * 90 * D2R)
        k = math.sqrt(c * c + (depth_ratio * s) ** 2)
        tw, bw = top_w * k, (bot_w + flare) * k
        pts = [(-tw * 0.75, y0 - 3), (0, y0 - 6), (tw * 0.75, y0 - 3), (tw, y0 + 16), (tw * 0.93, (y0 + y1) / 2),
               (bw, y1 - 6), (bw * 0.7, y1), (-bw * 0.7, y1), (-bw, y1 - 6), (-tw * 0.93, (y0 + y1) / 2),
               (-tw, y0 + 16)]
        return catmull(pts, tension=0.45), (y0, y1, tw, bw)

    def draw_torso(self, canvas, S, P, t, back):
        pass

    def draw_neck(self, canvas, S, P, t):
        w = 11 if not self.adult else 14
        top = S["head_cy"] + 20
        p = rrect(-w, top, 2 * w, S["neck_y"] + 16 - top, w * 0.6)
        canvas.drawPath(p, fill(self.skin))
        sx = math.sin(t * 90 * D2R) * 6
        canvas.save(); canvas.clipPath(p, doAntiAlias=True)
        canvas.drawOval(skia.Rect(-w * 2 + sx, top - 10, w * 2 + sx, S["head_cy"] + 64 + (6 if self.adult else 0)),
                        blurred(self.skin_sh, 2.5, 230))
        canvas.restore()
        for xx in (-w, w):
            canvas.drawLine(xx, top + 30, xx, S["neck_y"] + 12, stroke(self.line, 2.4))

    def draw_accessory_over(self, canvas, S, P, t, back):
        pass

    # ------------------------------------------------------------ head
    def head_shape(self, S, t):
        cy = S["head_cy"]
        Rx = 50 if not self.adult else 44
        Ry = 52 if not self.adult else 53
        if abs(t) >= 0.8:
            return self.profile_head(cy, Rx, Ry, 1 if t > 0 else -1), Rx, Ry, cy
        sn = math.sin(t * 90 * D2R)
        chin_y = cy + 53 + (7 if self.adult else 0)
        jaw_y = cy + (34 if not self.adult else 40)
        cx = sn * 3
        jl = (-0.74 - 0.10 * max(sn, 0) + 0.22 * max(-sn, 0)) * Rx
        jr = (0.74 + 0.10 * max(-sn, 0) - 0.22 * max(sn, 0)) * Rx
        jl = max(jl, -0.92 * Rx)
        jr = min(jr, 0.92 * Rx)
        chin_x = sn * Rx * 0.36
        pts = [(cx, cy - Ry - 2)]
        for a in (30, 60, 85):
            pts.append((cx + Rx * math.sin(a * D2R), cy - 6 - Ry * math.cos(a * D2R) * 0.98))
        pts += [(Rx * 0.99, cy + 8), (Rx * 0.93 - 0.08 * Rx * max(sn, 0), cy + 22), (jr, jaw_y),
                (chin_x + Rx * 0.3, chin_y - 6), (chin_x, chin_y), (chin_x - Rx * 0.3, chin_y - 6), (jl, jaw_y),
                (-Rx * 0.93 + 0.08 * Rx * max(-sn, 0), cy + 22), (-Rx * 0.99, cy + 8)]
        for a in (85, 60, 30):
            pts.append((cx - Rx * math.sin(a * D2R), cy - 6 - Ry * math.cos(a * D2R) * 0.98))
        head = catmull(pts, tension=0.5)
        # nose in near-profile
        if abs(t) > 0.6:
            sx = 1 if t > 0 else -1
            nx = sx * Rx * (0.95 + 0.12 * (abs(t) - 0.6) / 0.4)
            nose = catmull([(nx - sx * 8, cy + 2), (nx + sx * 7, cy + 19), (nx - sx * 3, cy + 24)], closed=True)
            head = union(head, nose)
        return head, Rx, Ry, cy

    def profile_head(self, cy, R, Ry, d):
        a = 1.0 if not self.adult else 1.0
        nose = 1.06 if not self.adult else 1.12
        chin = 1.0 if not self.adult else 1.12
        pts = [(-0.1, -1.04), (0.55, -0.88), (0.86, -0.38), (0.93, 0.0), (0.9, 0.14), (nose, 0.38), (0.95, 0.47),
               (0.97, 0.62), (0.92, 0.73), (0.92, 0.86 * chin), (0.7, 1.0 * chin), (0.25, 0.93 * chin),
               (-0.12, 0.62), (-0.55, 0.5), (-0.95, 0.08), (-0.86, -0.62)]
        return catmull([(d * x * R, cy + y * Ry) for x, y in pts], tension=0.5)

    def draw_head(self, canvas, S, P, t, back):
        head, Rx, Ry, cy = self.head_shape(S, t)
        # ears (the ear facing the camera in side views is drawn over the head)
        ears_front = []
        if not back:
            for az in (-92, 92):
                x, c = az_x(az, t, Rx)
                if c > 0.6:
                    ears_front.append(x)
                elif c > -0.25:
                    self.draw_ear(canvas, x * 1.02, cy)
        cel(canvas, head, self.skin, shadow=self.skin_sh, lw=3, sdist=Rx * 0.22)
        for x in ears_front:
            self.draw_ear(canvas, x - (6 if t > 0 else -6), cy)
        if back:
            self.draw_hair(canvas, S, P, t, Rx, Ry, cy, back=True)
            return
        # blush
        for az in ((-42, 42) if abs(t) < 0.8 else ()):
            x, c = az_x(az, t, Rx * 0.92)
            if c > 0.1:
                canvas.drawOval(skia.Rect(x - 10 * c, cy + 22, x + 10 * c, cy + 32),
                                blurred("#f08f7a", 4, int(55 + 80 * P.blush)))
        self._brows = []
        self.draw_face(canvas, S, P, t, Rx, Ry, cy)
        self.draw_hair(canvas, S, P, t, Rx, Ry, cy, back=False)
        for bx, by, bc, bs in self._brows:   # brows read through the fringe
            self.draw_brow(canvas, bx, by, bc, bs, P)
        self.draw_head_extra(canvas, S, P, t, Rx, Ry, cy)

    def draw_ear(self, canvas, x, cy):
        ear = ellipse(x, cy + 8, 9, 13)
        cel(canvas, ear, self.skin, lw=2.5)
        canvas.drawArc(skia.Rect(x - 4, cy + 1, x + 4, cy + 15), -80, 160, False, stroke(self.skin_sh, 2))

    def draw_head_extra(self, canvas, S, P, t, Rx, Ry, cy):
        pass

    def draw_back_hair(self, canvas, S, P, t, back):
        pass

    def draw_hair(self, canvas, S, P, t, Rx, Ry, cy, back):
        pass

    # ------------------------------------------------------------ face
    def eye_x(self, t, Rx, side):
        sn = math.sin(t * 90 * D2R)
        return sn * Rx * 0.46 + side * Rx * 0.43 * (1 - side * sn * 0.42), 1 - max(0.0, side * sn) * 0.55

    def draw_face_profile(self, canvas, S, P, t, Rx, Ry, cy):
        d = 1 if t > 0 else -1
        ex, ey = d * 0.6 * Rx, cy + 6
        self.draw_eye(canvas, ex, ey, 0.4, d, P.blink, 0.8 * d, P.look[1], P.expr, P)
        self._brows.append((ex + d * 2, ey - (28 if not self.adult else 22) - 7 * P.brows, 0.45, d))
        canvas.drawOval(skia.Rect(d * 0.55 * Rx - 9, cy + 22, d * 0.55 * Rx + 9, cy + 32), blurred("#f08f7a", 4, 70))
        self.draw_freckles(canvas, d * 0.88 * Rx, cy, 0.0 if False else d * 0.01)
        self.draw_moustache(canvas, d * 0.82 * Rx, cy, 0.0, P)
        mx, my = d * 0.86 * Rx, cy + 0.68 * Ry + (3 if self.adult else 0)
        v = P.mouth
        openv = {"X": 0, "A": 0, "B": 3, "C": 6, "D": 10, "E": 7, "F": 4, "G": 3, "H": 7}.get(v, 0)
        if openv == 0:
            path = skia.Path()
            path.moveTo(mx + d * 8, my)
            path.quadTo(mx, my + 2 + 3 * P.smile, mx - d * 6, my - 2 * P.smile)
            canvas.drawPath(path, stroke(self.line, 3))
        else:
            path = poly([(mx + d * 9, my - 2), (mx - d * 5, my - 1), (mx - d * 3, my + openv * 0.6), (mx + d * 8, my + openv)])
            canvas.drawPath(path, fill("#5a1f1f"))
            canvas.drawPath(path, stroke(self.line, 2.4))

    def draw_face(self, canvas, S, P, t, Rx, Ry, cy):
        if abs(t) >= 0.8:
            return self.draw_face_profile(canvas, S, P, t, Rx, Ry, cy)
        ey = cy + 6
        expr = P.expr
        lookx, looky = P.look
        sn = math.sin(t * 90 * D2R)
        for k, az in enumerate((-26, 26)):
            side = -1 if az < 0 else 1
            # eyes sit on the (flatter) face plane: the far eye compresses but never leaves the face
            x, c = self.eye_x(t, Rx, side)
            side = -1 if az < 0 else 1
            blink = P.blink
            if expr == "wink" and side == 1:
                blink = 1.0
            if expr in ("laugh",):
                blink = 0.85
            self.draw_eye(canvas, x, ey, c, side, blink, lookx, looky, expr, P)
            self._brows.append((x, ey - (28 if not self.adult else 22) - 7 * P.brows, c, side))
        # nose
        nx, nc = math.sin(t * 90 * D2R) * Rx * 0.5, 1.0
        if abs(t) <= 0.6:
            sx = math.sin(t * 90 * D2R)
            path = skia.Path()
            path.moveTo(nx + 1 + sx * 2, cy + 14)
            path.quadTo(nx + 5 * (1 if sx >= 0 else -1) + sx * 4, cy + 24, nx - 1 + sx * 3, cy + 26)
            canvas.drawPath(path, stroke(darker(self.skin_sh, 0.2), 2.4))
            canvas.drawOval(skia.Rect(nx - 4 + sx * 6, cy + 16, nx + 4 + sx * 6, cy + 23),
                            blurred("#ffffff", 2, 70))
        self.draw_freckles(canvas, nx, cy, t)
        self.draw_moustache(canvas, nx, cy, t, P)
        mx, mc = math.sin(t * 90 * D2R) * Rx * 0.34, math.cos(t * 90 * D2R)
        self.draw_mouth(canvas, mx, cy + 38 + (4 if self.adult else 0), max(mc, 0.35), P)

    def draw_freckles(self, canvas, nx, cy, t):
        pass

    def draw_moustache(self, canvas, nx, cy, t, P):
        pass

    def draw_eye(self, canvas, x, y, c, side, blink, lx, ly, expr, P):
        rx, ry = 12.5 * (0.45 + 0.55 * c), 15
        if self.adult:
            rx, ry = 10.5 * (0.45 + 0.55 * c), 11.5
        wide = 1 + 0.08 * max(0.0, P.brows)   # eyes open wider in wonder
        rx, ry = rx * wide, ry * wide
        if blink >= 0.8:
            path = skia.Path()
            if expr == "laugh":
                path.moveTo(x - rx, y + 2)
                path.quadTo(x, y - ry * 0.9, x + rx, y + 2)
            else:
                path.moveTo(x - rx, y)
                path.quadTo(x, y + ry * 0.5, x + rx, y)
            canvas.drawPath(path, stroke(self.line, 3.2))
            return
        squint = 0.25 if expr == "bitter" else 0.0
        top = y - ry * (1 - blink - squint)
        eye = ellipse(x, y, rx, ry)
        lid_cut = rrect(x - rx - 2, top, rx * 2 + 4, ry * 3, 1)
        eye = inter(eye, lid_cut) if blink + squint > 0 else eye
        canvas.drawPath(eye, fill("#fffdf8"))
        canvas.save()
        canvas.clipPath(eye, doAntiAlias=True)
        # looking up must not push the iris under the lid (reads as a scowl)
        ix, iy = x + lx * rx * 0.4, y + ly * ry * (0.28 if ly > 0 else 0.12)
        ir = ry * 0.72
        canvas.drawCircle(ix, iy, ir, fill(self.eye_iris))
        canvas.drawCircle(ix, iy, ir, grad_paint(rad_grad((ix, iy + ir * 0.4), ir,
                                                        [C(lighter(self.eye_iris, 0.4), 200), C(self.eye_iris, 0)])))
        canvas.drawCircle(ix, iy, ir * 0.48, fill("#1d0f0a"))
        canvas.drawCircle(ix + ir * 0.32, iy - ir * 0.38, ir * 0.27, fill("#ffffff"))
        canvas.drawCircle(ix - ir * 0.3, iy + ir * 0.35, ir * 0.12, fill("#ffffff", 200))
        # upper lid shadow
        canvas.drawPath(shifted(eye, 0, 3), skia.Paint(AntiAlias=True, Color=C("#000000", 0)))
        canvas.drawRect(skia.Rect(x - rx, top - 2, x + rx, top + 3.5), blurred("#7a5040", 1.5, 70))
        canvas.restore()
        # upper lash line
        lid = skia.Path()
        ly = y - ry * 0.55 + (top - (y - ry)) * 0.6
        lid.moveTo(x - rx - 0.5, ly)
        lid.quadTo(x, top - 3.5, x + rx + 0.5, ly)
        canvas.drawPath(lid, stroke(self.line, 3.2))
        canvas.drawArc(skia.Rect(x - rx * 0.8, y + ry * 0.3, x + rx * 0.8, y + ry * 1.05), 30, 120, False,
                       stroke(darker(self.skin_sh, 0.1), 1.4, 120))

    def draw_brow(self, canvas, x, y, c, side, P):
        w = 12.5 * (0.5 + 0.5 * c)
        tilt = P.brow_tilt * 5 + 3 * max(0.0, P.brows)   # raised brows lift the inner ends (surprise)
        if P.expr == "bitter":
            tilt = 4
        if P.expr == "think":
            tilt = -3 if side < 0 else 3
        inner = x - side * w
        outer = x + side * w
        path = skia.Path()
        path.moveTo(inner, y + 1 - tilt)
        path.quadTo(x, y - 7, outer, y + 1)
        canvas.drawPath(path, stroke(self.brow_color(), 4.0 if not self.adult else 3.4))

    def brow_color(self):
        return darker(self.hair, 0.25)

    def draw_mouth(self, canvas, x, y, c, P):
        v = P.mouth
        sm = P.smile
        w = 15 * (0.55 + 0.45 * c)
        expr = P.expr
        if expr == "bitter" and v == "X":
            # scrunched wavy mouth
            path = skia.Path()
            path.moveTo(x - w, y + 3)
            path.cubicTo(x - w / 2, y - 4, x - w / 4, y + 6, x, y + 1)
            path.cubicTo(x + w / 4, y - 4, x + w / 2, y + 6, x + w, y + 1)
            canvas.drawPath(path, stroke(self.line, 3))
            return
        if v == "A":
            mw = w * 0.78
            canvas.drawLine(x - mw, y + 1, x + mw, y + 1, stroke(self.line, 4.2))
            canvas.drawArc(skia.Rect(x - mw * 0.6, y + 2, x + mw * 0.6, y + 10), 20, 140, False,
                           stroke(darker(self.skin, 0.3), 2.2, 180))
            return
        if v == "X":
            path = skia.Path()
            curve = 6 * sm
            path.moveTo(x - w, y - curve * 0.6)
            path.quadTo(x, y + curve * 1.1, x + w, y - curve * 0.6)
            canvas.drawPath(path, stroke(self.line, 3.2 if v == "X" else 3.8))
            if sm > 0.5:
                for s in (-1, 1):
                    canvas.drawLine(x + s * w, y - curve * 0.6, x + s * (w + 3), y - curve * 0.6 - 3,
                                    stroke(self.line, 2.4))
            return
        # open shapes: (half width, top, bottom, teeth_top, teeth_bottom, tongue)
        shapes = {
            "B": (0.8, -2, 6, True, False, False),
            "C": (0.95, -4, 11, True, False, True),
            "D": (1.0, -5, 18, True, False, True),
            "E": (0.62, -4, 13, False, False, True),
            "F": (0.42, -3, 7, False, False, False),
            "G": (0.8, -2, 6, True, False, False),
            "H": (0.9, -4, 13, True, False, True),
        }
        hw, top, bot, tt, tb, tongue = shapes.get(v, shapes["B"])
        mw = w * hw
        lift = 4 * sm
        path = skia.Path()
        if v in ("E", "F"):
            path.addOval(skia.Rect(x - mw, y + top, x + mw, y + bot))
        else:
            path.moveTo(x - mw, y - lift)
            path.cubicTo(x - mw * 0.6, y + top - 1, x + mw * 0.6, y + top - 1, x + mw, y - lift)
            path.cubicTo(x + mw * 0.75, y + bot + 2, x - mw * 0.75, y + bot + 2, x - mw, y - lift)
            path.close()
        canvas.drawPath(path, fill("#5a1f1f"))
        canvas.save()
        canvas.clipPath(path, doAntiAlias=True)
        if tongue:
            canvas.drawOval(skia.Rect(x - mw * 0.7, y + bot - 9, x + mw * 0.7, y + bot + 8), fill("#e0707a"))
        if v == "H":
            canvas.drawOval(skia.Rect(x - mw * 0.35, y + top - 1, x + mw * 0.35, y + top + 9), fill("#e0707a"))
        if tt:
            canvas.drawRect(skia.Rect(x - mw, y + top - 4, x + mw, y + top + 4.5), fill("#fffaf2"))
        if v == "G":
            canvas.drawRect(skia.Rect(x - mw, y + top - 4, x + mw, y + top + 6), fill("#fffaf2"))
        canvas.restore()
        canvas.drawPath(path, stroke(self.line, 2.8))
        if v == "G":
            canvas.drawLine(x - mw * 0.8, y + bot + 1, x + mw * 0.8, y + bot + 1, stroke(darker(self.skin, 0.35), 2.6))
