"""Director: timing context, word anchors, lip-sync, acting helpers and the parallel frame renderer.

Everything is driven by the voice timeline (output/align/*.json). The film timeline is the voice timeline
plus holds (timeline.py); visuals are anchored on spoken words, so they appear exactly on the word.
"""
import json, math, os, re, subprocess, sys, unicodedata, bisect, hashlib
import numpy as np
import skia
from .gfx import W, H, ROOT, ease, lerp, apply_grain, vignette, surface, C
from .puppet import Pose
from . import timeline as TLm

ALIGN = os.path.join(ROOT, "output", "align")
FPS = TLm.FPS


def norm(s):
    s = unicodedata.normalize("NFD", s.lower())
    s = "".join(ch for ch in s if unicodedata.category(ch) != "Mn")
    return re.sub(r"[^a-z0-9]+", "", s)


class Data:
    def __init__(self):
        self.words = json.load(open(os.path.join(ALIGN, "words.json"), encoding="utf-8"))
        d = json.load(open(os.path.join(ALIGN, "lines.json"), encoding="utf-8"))
        self.lines = d["lines"]
        self.scenes = d["scenes"]
        vis = json.load(open(os.path.join(ALIGN, "visemes.json"), encoding="utf-8"))
        self.vis = {int(k): (np.array([c[0] for c in v]), [c[1] for c in v]) for k, v in vis.items()}
        self.by_line = {}
        for i, w in enumerate(self.words):
            self.by_line.setdefault(w["line"], []).append(w)
        self.line_starts = [l["start"] for l in self.lines]

    def word(self, line, key, occ=0, end=False):
        """voice time of the first word in `line` whose normalized form starts with `key` (occ-th match)."""
        k = norm(key)
        for exact in (True, False):
            n = 0
            for w in self.by_line[line]:
                ww = norm(w["w"])
                if (ww == k) if exact else ww.startswith(k):
                    if n == occ:
                        return w["e"] if end else w["s"]
                    n += 1
        raise KeyError(f"word {key!r} (occ {occ}) not in line {line}: " +
                       " ".join(w["w"] for w in self.by_line[line]))

    def phrase(self, line, text):
        """voice time of a multi-word phrase start."""
        toks = [norm(t) for t in text.split()]
        ws = self.by_line[line]
        for i in range(len(ws) - len(toks) + 1):
            if all(norm(ws[i + j]["w"]).startswith(toks[j]) for j in range(len(toks))):
                return ws[i]["s"]
        raise KeyError(f"phrase {text!r} not in line {line}")

    def active_line(self, v):
        i = bisect.bisect_right(self.line_starts, v) - 1
        if i >= 0 and v <= self.lines[i]["end"] + 0.05:
            return self.lines[i]
        return None

    def viseme(self, line_id, v):
        ts, sh = self.vis[line_id]
        i = int(np.searchsorted(ts, v, side="right")) - 1
        return sh[i] if i >= 0 else "X"


DATA = None


def data():
    global DATA
    if DATA is None:
        DATA = Data()
    return DATA


class Ctx:
    """Per-frame context. T = film seconds. v = voice seconds (frozen at the hold point during a hold)."""

    def __init__(self, frame):
        self.frame = frame
        self.T = frame / FPS
        v, hold, th = TLm.f2a(self.T)
        self.hold, self.th = hold, th
        self.v = v if v is not None else hold["at"]
        self.d = data()

    # --- anchors (all return FILM time)
    def F(self, vt):
        return TLm.a2f(vt)

    def at(self, line, key=None, occ=0, end=False):
        d = self.d
        if key is None:
            vt = d.lines[line]["end" if end else "start"]
        elif " " in key:
            vt = d.phrase(line, key)
        else:
            vt = d.word(line, key, occ, end)
        return self.F(vt)

    def hold_range(self, kind):
        for h in TLm.holds():
            if h["kind"] == kind:
                e = TLm.a2f(h["at"]) if kind != "outro" else TLm.a2f(h["at"]) + h["dur"]
                return e - h["dur"], e
        raise KeyError(kind)

    def since(self, line, key=None, occ=0, end=False):
        return self.T - self.at(line, key, occ, end)

    def ap(self, line, key=None, dur=0.45, occ=0, delay=0.0):
        """0..1 appear progress starting on a word."""
        return max(0.0, min(1.0, (self.since(line, key, occ) - delay) / dur))

    def between(self, t0, t1):
        return t0 <= self.T < t1

    # --- speech
    def speaking(self, name):
        if self.hold is not None:
            return None
        l = self.d.active_line(self.v)
        if l and l["speaker"] == name:
            return l
        return None

    def mouth(self, name):
        l = self.speaking(name)
        if not l:
            return "X"
        return self.d.viseme(l["id"], self.v)

    def talk_energy(self, name):
        """0..1 envelope while the character speaks (word onsets), for head/gesture motion."""
        l = self.speaking(name)
        if not l:
            return 0.0
        e = 0.0
        for w in self.d.by_line[l["id"]]:
            if w["s"] <= self.v <= w["e"] + 0.2:
                e = max(e, 1.0 - (self.v - w["s"]) / (w["e"] - w["s"] + 0.25))
        return max(0.0, min(1.0, e))


def hrand(*k):
    h = hashlib.md5(repr(k).encode()).digest()
    return int.from_bytes(h[:4], "little") / 2 ** 32


def blink_amount(name, T):
    """deterministic natural blinking: every 2.2-5 s, 0.13 s long."""
    t = 0.0
    i = 0
    period_t = int(T // 6)
    # walk blink times inside the 6 s bucket and previous one
    best = 0.0
    for b in (period_t - 1, period_t):
        tt = b * 6.0
        j = 0
        while tt < (b + 1) * 6.0:
            tt += 2.2 + 2.8 * hrand(name, b, j)
            j += 1
            d = T - tt
            if 0 <= d < 0.14:
                best = max(best, math.sin(d / 0.14 * math.pi))
    return best


class Track:
    """Keyframed pose parameters: keys = [(film_time, {param: value}), ...]; eased interpolation."""

    def __init__(self, keys, ease_dur=0.5):
        self.keys = sorted(keys, key=lambda k: k[0])
        self.ease_dur = ease_dur

    def __call__(self, T):
        out = {}
        params = set()
        for _, kv in self.keys:
            params.update(kv.keys())
        for p in params:
            ks = [(t, kv[p], kv.get("_d", self.ease_dur)) for t, kv in self.keys if p in kv]
            if T < ks[0][0]:
                continue   # a parameter only takes effect from its first key
            prev = None
            val = ks[0][1]
            for t, value, dd in ks:
                if T >= t:
                    prev = (t, value, dd)
                    val = value
            if prev is not None:
                idx = ks.index(prev)
                if idx > 0:
                    t, value, dd = prev
                    f = min(1.0, (T - t) / dd)
                    a = ks[idx - 1][1]
                    val = blend(a, value, ease(f))
            out[p] = val
        return out


def blend(a, b, f):
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return a + (b - a) * f
    if isinstance(a, tuple) and isinstance(b, tuple):
        # different lengths (e.g. an arm with the optional 3rd value): the missing values come from the other key
        n = max(len(a), len(b))
        a = tuple(a) + tuple(b[len(a):n])
        b = tuple(b) + tuple(a[len(b):n])
        return tuple(x if y is None else y if x is None else x + (y - x) * f for x, y in zip(a, b))
    return b if f > 0.5 else a


def act(ctx, name, base=None, track=None, listen_to=None, idle=1.0, talk=1.0, **over):
    """Build a Pose: base + keyframed track + idle breathing + blinks + lip-sync + speech head motion."""
    p = Pose(**(base or {}))
    if track is not None:
        p.update(track(ctx.T))
    p.update(over)
    T = ctx.T
    ph = hrand(name) * 10
    p["bob"] = p.get("bob", 0) + idle * math.sin(T * 2.1 + ph) * 1.6
    if p.get("blink", 0) == 0:
        p["blink"] = blink_amount(name, T)
    m = ctx.mouth(name)
    p["mouth"] = m
    e = ctx.talk_energy(name)
    if ctx.speaking(name):
        p["head_nod"] = p.get("head_nod", 0) + talk * (2.2 * e + 1.2 * math.sin(T * 5.3 + ph))
        p["head_tilt"] = p.get("head_tilt", 0) + talk * 2.5 * math.sin(T * 1.7 + ph)
        p["brows"] = p.get("brows", 0) + 0.25 * e
    else:
        p["head_tilt"] = p.get("head_tilt", 0) + idle * 1.2 * math.sin(T * 0.9 + ph)
    if listen_to and ctx.speaking(listen_to):
        # listener: gentle nods on the speaker's word onsets
        p["head_nod"] = p.get("head_nod", 0) + 1.6 * ctx.talk_energy(listen_to)
    return p


# ------------------------------------------------------------------ shots & rendering
class Shot:
    def __init__(self, start, end, fn, name="", fade_in=0.0):
        self.start, self.end, self.fn, self.name, self.fade_in = start, end, fn, name, fade_in


def finish_frame(canvas, ctx, vig=80):
    vignette(canvas, strength=vig)
    apply_grain(canvas, seed=(ctx.frame // 3) % 4)


def render_frame(shots, frame, scale=1.0):
    ctx = Ctx(frame)
    s = surface(int(W * scale), int(H * scale))
    c = s.getCanvas()
    c.scale(scale, scale)
    c.clear(C("#000000"))
    cur = None
    for sh in shots:
        if sh.start <= ctx.T < sh.end:
            cur = sh
    if cur is None:
        cur = shots[-1] if ctx.T >= shots[-1].start else shots[0]
    c.save()
    cur.fn(c, ctx, ctx.T - cur.start)
    c.restore()
    if cur.fade_in > 0 and ctx.T - cur.start < cur.fade_in:
        # cross-dissolve from the previous shot
        prev = [sh for sh in shots if sh.end <= cur.start + 1e-6]
        if prev:
            ps = prev[-1]
            f = ease((ctx.T - cur.start) / cur.fade_in)
            s2 = surface(int(W * scale), int(H * scale))
            c2 = s2.getCanvas(); c2.scale(scale, scale)
            c2.save(); ps.fn(c2, ctx, ctx.T - ps.start); c2.restore()
            img = s.makeImageSnapshot()
            p = skia.Paint(); p.setAlphaf(f)
            c2.resetMatrix()
            c2.drawImage(img, 0, 0, skia.SamplingOptions(), p)
            s = s2
            c = c2
            c.scale(scale, scale)
    c.resetMatrix(); c.scale(scale, scale)
    from .photos import draw_photos       # real-photo windows ride on top of every shot
    draw_photos(c, ctx)
    finish_frame(c, ctx)
    return s


def frame_bytes(s):
    img = s.makeImageSnapshot()
    arr = img.toarray(colorType=skia.kRGBA_8888_ColorType)
    return arr[:, :, :3].tobytes()


def render_range(build, f0, f1, out, scale=1.0, crf=17):
    shots = build()
    w, h = int(W * scale), int(H * scale)
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}",
                          "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", str(crf),
                          "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    for f in range(f0, f1):
        p.stdin.write(frame_bytes(render_frame(shots, f, scale)))
        if (f - f0) % 240 == 0:
            print(f"  {os.path.basename(out)} {f - f0}/{f1 - f0}", flush=True)
    p.stdin.close()
    p.wait()
