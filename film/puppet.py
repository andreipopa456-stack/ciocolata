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
        # arms: (a, e[, fwd]) a = shoulder angle (0 down, 90 out to the side, 180 straight up),
        # e = elbow bend (the forearm folds toward the body below the shoulder line, toward the head above it),
        # fwd = optional: how far the hand comes forward (+) or back (-) in 3/4 views (default from the bend).
        # Named poses: ARM_POSES below.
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


# Named arm poses (pose keys armL/armR + handL/handR). Same values for every character, so gestures match.
ARM_POSES = {
    "jos":       dict(arm=(8, 10), hand="open"),          # relaxed, hanging
    "salut":     dict(arm=(150, 40), hand="wave"),        # big wave hello (forearm up)
    "arată":     dict(arm=(95, 20), hand="point"),        # pointing to the side
    "arată_sus": dict(arm=(150, 40), hand="point"),       # pointing up
    "șold":      dict(arm=(45, 92, -0.15), hand="fist"),  # hand on hip
    "explică":   dict(arm=(60, 90), hand="open"),         # explaining gesture, hand in front
    "ține":      dict(arm=(14, 118), hand="hold"),        # holding something in front of the chest
    "ține2":     dict(arm=(40, 110), hand="hold"),        # holding with both hands (use on both arms)
    "sus":       dict(arm=(140, 40), hand="open"),        # arms raised (use on both arms)
    "gândește":  dict(arm=(22, 150), hand="point"),       # finger toward the chin
    "pe_cap":    dict(arm=(150, 80), hand="open"),        # hand on top of the head (cap, hairnet)
    "soare":     dict(arm=(150, 100), hand="open"),       # shading the eyes from the sun
}


def arms(L=None, R=None, **kw):
    """Pose kwargs from named arm poses: arms(R="salut", L="jos") -> dict(armR=..., handR=..., ...)."""
    out = {}
    for side, name in (("L", L), ("R", R)):
        if name:
            p = ARM_POSES[name]
            out["arm" + side] = p["arm"]
            out["hand" + side] = p["hand"]
    out.update(kw)
    return out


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
        # ground shadow
        canvas.drawOval(skia.Rect(-70 if not self.adult else -90, -10, 70 if not self.adult else 90, 10),
                        blurred("#2b160c", 6, 70))
        # limb placement on the body cylinder
        sgn = -1 if back else 1
        legL_x, legL_c = az_x(-90 * sgn, t, S["hipR"])
        legR_x, legR_c = az_x(90 * sgn, t, S["hipR"])
        legs = [("L", legL_x, legL_c, P.legL), ("R", legR_x, legR_c, P.legR)]
        legs.sort(key=lambda l: l[2])
        # arms: 3D joint positions projected for this view; behind the body or in front of it
        arms = [(self.arm_geometry(S, P, "L"), P.handL), (self.arm_geometry(S, P, "R"), P.handR)]
        arms.sort(key=lambda a: a[0]["depth"])
        far_arms = [a for a in arms if not a[0]["front"]]
        near_arms = [a for a in arms if a[0]["front"]]
        # a raised arm whose hand stays beside the head goes behind the head (not across the cheek);
        # a hand that reaches over the head or the face (cap, shading the eyes) stays in front
        head_rx = 44 if self.adult else 50
        beside = [a for a in near_arms if not back and a[0]["raised"] and abs(a[0]["hand"][0]) > head_rx * 0.8]
        near_arms = [a for a in near_arms if a not in beside]
        self.draw_back_hair(canvas, S, P, t, back)
        for g, hand in far_arms:
            self.draw_arm(canvas, g, hand, far=True)
        for l in legs:
            self.draw_leg(canvas, S, P, t, *l)
        self.draw_torso(canvas, S, P, t, back)
        self.draw_neck(canvas, S, P, t)
        if back:
            for g, hand in near_arms:
                self.draw_arm(canvas, g, hand, far=False)
        for g, hand in beside:
            self.draw_arm(canvas, g, hand, far=False)
        canvas.save()
        ht = t if P.head_turn is None else P.head_turn
        canvas.translate(0, S["head_cy"])
        canvas.rotate(P.head_tilt)
        canvas.translate(0, -S["head_cy"])
        self.draw_head(canvas, S, P, ht, back)
        canvas.restore()
        self.draw_accessory_over(canvas, S, P, t, back)
        if not back:
            for g, hand in near_arms:
                self.draw_arm(canvas, g, hand, far=False)
        canvas.restore()

    def hand_pos(self, x, y, scale, pose, side="R", flip=False):
        """screen position of a hand for holding props (same arm geometry as the drawing)."""
        P = pose if isinstance(pose, Pose) else Pose(**(pose or {}))
        g = self.arm_geometry(self.skeleton(P), P, side)
        hx, hy = g["hand"]
        r = 14.5 if not self.adult else 16
        return x + (-hx if flip else hx) * scale, y + (hy + r * 0.5) * scale

    # ------------------------------------------------------------ limbs
    def limb_points(self, x0, y0, side, a, e, l1, l2):
        """2D chain in the body's frontal plane (front view). Kept for legs; arms use arm_geometry."""
        s = -1 if side == "L" else 1
        a1 = a * D2R
        ex, ey = x0 + s * math.sin(a1) * l1, y0 + math.cos(a1) * l1
        a2 = (a - e) * D2R
        hx, hy = ex + s * math.sin(a2) * l2, ey + math.cos(a2) * l2
        return (ex, ey), (hx, hy), a2

    @staticmethod
    def elbow_dir(a):
        """Which way the elbow bends, -1..+1, from the shoulder angle a (degrees; 0 = arm down, 90 = out
        to the side, 180 = straight up).

        A real elbow folds the forearm toward the body's midline. With the arm lowered that means the
        forearm swings inward across the front of the body (forearm angle a - e). With the arm raised
        above the shoulder the same fold carries the hand up and over toward the head (a + e): waving,
        pointing up, cheering, a hand on the head. The old rig always used a - e, so every raised arm
        folded outward and down (a reversed elbow). The change of side is smoothed between 75 and 105
        degrees, where the forearm passes through straight, so animated arms never pop."""
        f = min(1.0, max(0.0, (a - 75.0) / 30.0))
        return 2 * f * f * (3 - 2 * f) - 1

    def arm_geometry(self, S, P, side):
        """Shoulder, elbow and hand of one arm for the pose's view.

        The arm is built in body space (x to the body's side, y down, z toward the body's front) and turned
        with the body (turn: 0 front, +-0.5 three-quarter, back view = 180 deg), so in 3/4 views the far
        arm really sits on the far side and goes behind the torso, and a bent forearm comes forward."""
        back = abs(P.turn) > 1.5
        t = 0.0 if back else P.turn
        th = math.pi if back else t * 90 * D2R
        s = -1 if side == "L" else 1
        arm = P.armL if side == "L" else P.armR
        a, e = arm[0], arm[1]
        fwd_over = arm[2] if len(arm) > 2 and arm[2] is not None else None
        up, fo = S["up"], S["fo"]
        r_up = 15 if not self.adult else 17
        # shoulder joint; it rises a little (and tucks in) as the arm goes above the shoulder line
        rise = min(1.0, max(0.0, (a - 80.0) / 80.0))
        bx, by, bz = s * (S["shR"] * 0.92 - 3 * rise), S["sh_y"] + 10 - 8 * rise, 0.0
        # upper arm in the frontal plane
        ex, ey, ez = bx + s * math.sin(a * D2R) * up, by + math.cos(a * D2R) * up, 0.0
        # forearm: in-plane fold toward the midline (see elbow_dir) + forward component of the bend
        k = self.elbow_dir(a)
        a2 = (a + k * e) * D2R
        fwd = (0.18 + 0.57 * (1 - k) / 2) * math.sin(min(180.0, abs(e)) * D2R)
        if fwd_over is not None:    # e.g. hands on hips: the bent forearm goes back to the hip, not forward
            fwd = fwd_over
        hx, hy, hz = ex + s * math.sin(a2) * fo, ey + math.cos(a2) * fo, fo * fwd
        # turn the body: rotate about the vertical axis
        cs, sn = math.cos(th), math.sin(th)

        def rot(x, z):
            return x * cs + z * sn, z * cs - x * sn
        bx2, bz2 = rot(bx, bz)
        ex2, ez2 = rot(ex, ez)
        hx2, hz2 = rot(hx, hz)
        if bz2 < 0 and not back:
            # far shoulder in 3/4: cheat it out to the torso's silhouette so a raised far arm clears the head
            d = S["shR"] * 0.92 * (1 if bx2 >= 0 else -1) - bx2
            w_ = min(1.0, -bz2 / (S["shR"] * 0.5))
            bx2 += d * w_; ex2 += d * w_ * 0.8; hx2 += d * w_ * 0.6
        # 2D direction of the forearm for the hand drawing (fall back to the whole arm when foreshortened)
        dx, dy = hx2 - ex2, hy - ey
        if math.hypot(dx, dy) < fo * 0.35:
            dx, dy = dx + (ex2 - bx2) * 0.5, dy + (ey - by) * 0.5
        ang = math.atan2(s * dx, dy)    # draw_hand convention: (s*sin(ang), cos(ang)) along the forearm
        depth = bz2 / S["shR"]
        hand_fwd = hz2 / fo
        if back:
            front = (a > 65 or e > 45) and hand_fwd > -0.3
        elif depth < -0.3:     # far side: only a hand reaching well forward comes over the body
            front = hand_fwd > 0.45
        elif depth > 0.3:      # near side in 3/4: always in front of the torso
            front = True
        else:                  # front view: hanging arms tuck behind the torso edge
            front = a > 65 or hand_fwd > 0.3
        return dict(side=side, shoulder=(bx2, by), elbow=(ex2, ey), hand=(hx2, hy), ang=ang, depth=depth,
                    front=front, r_up=r_up, raised=a > 105 and hy < by)

    def draw_arm(self, canvas, g, hand, far=False):
        side = g["side"]
        x0, y0 = g["shoulder"]
        ex, ey = g["elbow"]
        hx, hy = g["hand"]
        a2 = g["ang"]
        depth = g["depth"]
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
                # cuff gets the forearm's screen direction (sin, cos) = (dx, dy), whichever side the arm is on
                self.cuff(canvas, fx, fy, math.atan2(hx - ex, hy - ey), r_lo + 3, darker(sleeve, dim))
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
            # index finger on the thumb side of the fist (never from the middle of the hand), the other
            # fingers curled under it and the thumb tucked along the index: reads clearly as pointing
            px, py = s * dy, -s * dx                 # sideways unit vector toward the index/thumb side
            fist = ellipse(dx * r * 0.45, dy * r * 0.45, r * 0.82, r * 0.78)
            bx, by = dx * r * 0.7 + px * r * 0.42, dy * r * 0.7 + py * r * 0.42
            finger = capsule(bx, by, bx + dx * r * 1.45, by + dy * r * 1.45, r * 0.27, r * 0.23)
            curled = [ellipse(dx * r * 0.98 - px * r * k, dy * r * 0.98 - py * r * k, r * 0.27, r * 0.27)
                      for k in (0.05, 0.45)]
            thumb = capsule(dx * r * 0.15 + px * r * 0.7, dy * r * 0.15 + py * r * 0.7,
                            dx * r * 0.75 + px * r * 0.72, dy * r * 0.75 + py * r * 0.72, r * 0.25, r * 0.22)
            cel(canvas, union(fist, finger, thumb, *curled), skin, lw=2.4)
            for k in (0.05, 0.45):                   # knuckle creases of the curled fingers
                cx_, cy_ = dx * r * 0.98 - px * r * k, dy * r * 0.98 - py * r * k
                canvas.drawLine(cx_ - dx * r * 0.25, cy_ - dy * r * 0.25, cx_ - dx * r * 0.05,
                                cy_ - dy * r * 0.05, stroke(darker(skin, 0.35), 1.4, 170))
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
        # friendly, round face: cranium + soft cheek/jaw mass (no pointed chin)
        jaw_h = 0.62 if not self.adult else 0.74
        jaw_w = 0.9 if not self.adult else 0.8
        cranium = ellipse(sn * 2, cy - 6, Rx, Ry)
        jaw = ellipse(sn * Rx * 0.14, cy + 18, Rx * jaw_w, Ry * jaw_h)
        head = union(cranium, jaw)
        if abs(sn) > 0.05:   # cheek of the side turned to the camera
            d = 1 if sn > 0 else -1
            cheek = ellipse(d * Rx * (0.5 + 0.12 * abs(sn)), cy + 16, Rx * 0.46, Ry * 0.5)
            head = union(head, cheek)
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
               (0.97, 0.62), (0.94, 0.74), (0.88, 0.86 * chin), (0.66, 0.98 * chin), (0.3, 0.96 * chin),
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
        ix, iy = x + lx * rx * 0.32, y + ry * 0.06 + ly * ry * (0.22 if ly > 0 else 0.1)
        ir = ry * 0.84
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
        canvas.drawPath(lid, stroke(self.line, 2.8))

    def draw_brow(self, canvas, x, y, c, side, P):
        w = 12.5 * (0.5 + 0.5 * c)
        tilt = 2.5 + P.brow_tilt * 5 + 3 * max(0.0, P.brows)   # raised brows lift the inner ends (surprise)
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
