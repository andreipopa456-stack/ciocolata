"""Core drawing helpers on top of skia: smooth shapes, cel shading, textures, text."""
import math, os, functools
import numpy as np
import skia

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H = 1920, 1080


# ---------------------------------------------------------------- colors
def C(hexstr, a=255):
    h = hexstr.lstrip("#")
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    return skia.Color(r, g, b, a)


def mix(c1, c2, t):
    """mix two hex colors -> hex"""
    a = [int(c1.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4)]
    b = [int(c2.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4)]
    return "#" + "".join(f"{round(x + (y - x) * t):02x}" for x, y in zip(a, b))


def darker(c, t=0.25, toward="#3a1d1a"):
    return mix(c, toward, t)


def lighter(c, t=0.3, toward="#fff6e0"):
    return mix(c, toward, t)


# ---------------------------------------------------------------- paths
def catmull(points, closed=True, tension=0.5):
    """Smooth path through points (Catmull-Rom -> cubic bezier)."""
    p = skia.Path()
    n = len(points)
    if n < 2:
        return p
    pts = list(points)
    p.moveTo(*pts[0])
    rng = range(n) if closed else range(n - 1)
    for i in rng:
        p0 = pts[(i - 1) % n] if (closed or i > 0) else pts[i]
        p1 = pts[i]
        p2 = pts[(i + 1) % n]
        p3 = pts[(i + 2) % n] if (closed or i + 2 < n) else p2
        k = tension / 3 * 2
        c1 = (p1[0] + (p2[0] - p0[0]) * k / 2, p1[1] + (p2[1] - p0[1]) * k / 2)
        c2 = (p2[0] - (p3[0] - p1[0]) * k / 2, p2[1] - (p3[1] - p1[1]) * k / 2)
        p.cubicTo(*c1, *c2, *p2)
    if closed:
        p.close()
    return p


def poly(points, closed=True):
    p = skia.Path()
    p.moveTo(*points[0])
    for q in points[1:]:
        p.lineTo(*q)
    if closed:
        p.close()
    return p


def ellipse(cx, cy, rx, ry):
    p = skia.Path()
    p.addOval(skia.Rect(cx - rx, cy - ry, cx + rx, cy + ry))
    return p


def rrect(x, y, w, h, r):
    p = skia.Path()
    p.addRRect(skia.RRect.MakeRectXY(skia.Rect(x, y, x + w, y + h), r, r))
    return p


def capsule(x1, y1, x2, y2, r1, r2=None):
    """Tapered limb between two points."""
    r2 = r1 if r2 is None else r2
    ang = math.atan2(y2 - y1, x2 - x1)
    nx, ny = -math.sin(ang), math.cos(ang)
    pts = []
    steps = 10
    for i in range(steps + 1):  # end cap around p2
        a = ang - math.pi / 2 + math.pi * i / steps
        pts.append((x2 + math.cos(a) * r2, y2 + math.sin(a) * r2))
    for i in range(steps + 1):
        a = ang + math.pi / 2 + math.pi * i / steps
        pts.append((x1 + math.cos(a) * r1, y1 + math.sin(a) * r1))
    return poly(pts)


def transformed(path, m):
    q = skia.Path(path)
    q.transform(m)
    return q


def shifted(path, dx, dy):
    return transformed(path, skia.Matrix.Translate(dx, dy))


def op(a, b, kind):
    r = skia.Op(a, b, kind)
    return r if r is not None else skia.Path()


def union(*paths):
    out = skia.Path(paths[0])
    for p in paths[1:]:
        out = op(out, p, skia.PathOp.kUnion_PathOp)
    return out


def inter(a, b):
    return op(a, b, skia.PathOp.kIntersect_PathOp)


def diff(a, b):
    return op(a, b, skia.PathOp.kDifference_PathOp)


# ---------------------------------------------------------------- paints
def fill(color, a=255, aa=True):
    p = skia.Paint(AntiAlias=aa, Color=C(color, a) if isinstance(color, str) else color)
    return p


def stroke(color, w, a=255, cap=skia.Paint.kRound_Cap):
    p = skia.Paint(AntiAlias=True, Color=C(color, a), Style=skia.Paint.kStroke_Style,
                   StrokeWidth=w, StrokeCap=cap, StrokeJoin=skia.Paint.kRound_Join)
    return p


def lin_grad(p0, p1, colors, pos=None, alpha=255):
    return skia.GradientShader.MakeLinear([skia.Point(*p0), skia.Point(*p1)],
                                          [C(c, alpha) if isinstance(c, str) else c for c in colors], pos)


def rad_grad(c, r, colors, pos=None):
    return skia.GradientShader.MakeRadial(skia.Point(*c), r,
                                          [C(c_) if isinstance(c_, str) else c_ for c_ in colors], pos)


def grad_paint(shader, a=255):
    p = skia.Paint(AntiAlias=True, Shader=shader)
    p.setAlphaf(a / 255)
    return p


def blurred(color, sigma, a=255):
    p = fill(color, a)
    p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, sigma))
    return p


# ---------------------------------------------------------------- cel shading
LINE = "#3b2320"  # warm dark-brown outline used for every character


def cel(canvas, path, base, shadow=None, light=None, line=LINE, lw=3.0,
        sdir=(-1, -1), sdist=None, rim=True, grad=True, rimcol="#fff3d6"):
    """Fill a shape with soft cel shading.

    sdir: direction the light comes FROM (screen coords). Shadow is the part of the shape that
    remains when the shape is moved toward the light; rim light is a thin band on the lit side.
    """
    b = path.computeTightBounds()
    size = max(b.width(), b.height(), 1)
    sd = sdist if sdist is not None else size * 0.16
    shadow = shadow or darker(base, 0.28)
    light = light or lighter(base, 0.22)
    canvas.drawPath(path, fill(base))
    if grad:
        sh = lin_grad((b.left(), b.top()), (b.left(), b.bottom()),
                      [C(light, 70), C(base, 0), C(shadow, 50)], [0, 0.45, 1])
        canvas.drawPath(path, grad_paint(sh))
    # core shadow (hard-edged, slightly softened)
    sx, sy = sdir
    l = math.hypot(sx, sy) or 1
    sx, sy = sx / l, sy / l
    shp = diff(path, shifted(path, sx * sd, sy * sd))
    if not shp.isEmpty():
        p = fill(shadow, 150)
        p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, max(0.6, sd * 0.06)))
        canvas.save()
        canvas.clipPath(path, doAntiAlias=True)
        canvas.drawPath(shp, p)
        canvas.restore()
    if rim:
        rp = diff(path, shifted(path, -sx * sd * 0.22, -sy * sd * 0.22))
        if not rp.isEmpty():
            p = fill(rimcol, 120)
            p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 0.8))
            canvas.save()
            canvas.clipPath(path, doAntiAlias=True)
            canvas.drawPath(rp, p)
            canvas.restore()
    if lw:
        canvas.drawPath(path, stroke(line, lw))


def flat(canvas, path, color, line=LINE, lw=0, a=255):
    canvas.drawPath(path, fill(color, a))
    if lw:
        canvas.drawPath(path, stroke(line, lw))


# ---------------------------------------------------------------- textures
@functools.lru_cache(maxsize=8)
def paper_texture(w=W, h=H, seed=3, strength=0.045):
    """Subtle paper/brush grain (image), applied over every frame with overlay blending."""
    rng = np.random.default_rng(seed)
    n = rng.normal(0, 1, (h // 2, w // 2)).astype(np.float32)
    from scipy.ndimage import gaussian_filter, zoom
    a = gaussian_filter(n, 0.6) * 0.8 + gaussian_filter(rng.normal(0, 1, (h // 2, w // 2)), 3) * 1.2
    a = zoom(a, 2, order=1)[:h, :w]
    a = (a - a.mean()) / (a.std() + 1e-6)
    v = np.clip(128 + a * 255 * strength, 0, 255).astype(np.uint8)
    rgba = np.dstack([v, v, v, np.full_like(v, 255)])
    return skia.Image.fromarray(rgba, colorType=skia.kRGBA_8888_ColorType)


_GRAIN = {}


def apply_grain(canvas, w=W, h=H, a=0.45, seed=3):
    key = (w, h, seed)
    if key not in _GRAIN:
        _GRAIN[key] = paper_texture(w, h, seed=seed)
    img = _GRAIN[key]
    p = skia.Paint(BlendMode=skia.BlendMode.kOverlay)
    p.setAlphaf(a)
    canvas.drawImageRect(img, skia.Rect(0, 0, w, h), skia.SamplingOptions(), p)


def noise_paint(freq, octaves, seed, alpha, color="#000000", blend=skia.BlendMode.kMultiply):
    """Fractal noise used for painterly texture inside shapes."""
    sh = skia.PerlinNoiseShader.MakeFractalNoise(freq, freq, octaves, seed)
    # monochrome noise (luminance only) so textures never show coloured blotches
    gray = skia.ColorFilters.Matrix([0.33, 0.33, 0.33, 0, 0,
                                     0.33, 0.33, 0.33, 0, 0,
                                     0.33, 0.33, 0.33, 0, 0,
                                     0, 0, 0, 1, 0])
    p = skia.Paint(Shader=sh, BlendMode=blend, ColorFilter=gray)
    p.setAlphaf(alpha)
    return p


def textured(canvas, path, freq=0.02, octaves=3, seed=1, alpha=0.12, blend=skia.BlendMode.kOverlay):
    canvas.save()
    canvas.clipPath(path, doAntiAlias=True)
    canvas.drawPaint(noise_paint(freq, octaves, seed, alpha, blend=blend))
    canvas.restore()


def vignette(canvas, w=W, h=H, strength=110, color="#1a0d06"):
    sh = rad_grad((w / 2, h / 2), math.hypot(w, h) / 2,
                  [C(color, 0), C(color, 0), C(color, strength)], [0, 0.55, 1])
    canvas.drawRect(skia.Rect(0, 0, w, h), grad_paint(sh))


def soft_light(canvas, x, y, r, color="#fff1c8", a=90, blend=skia.BlendMode.kScreen):
    sh = rad_grad((x, y), r, [C(color, a), C(color, 0)])
    p = grad_paint(sh)
    p.setBlendMode(blend)
    canvas.drawCircle(x, y, r, p)


# ---------------------------------------------------------------- text
FONT_DIR = os.path.join(ROOT, "assets", "fonts")


STATIC_WEIGHTS = {"Nunito": (600, 700, 800, 900), "Baloo2": (500, 600, 700, 800)}


@functools.lru_cache(maxsize=64)
def typeface(name="Baloo2", weight=700):
    """Static instances generated from the variable fonts (tools: fonttools varLib.instancer)."""
    ws = STATIC_WEIGHTS[name]
    w = min(ws, key=lambda x: abs(x - weight))
    return skia.Typeface.MakeFromFile(os.path.join(FONT_DIR, f"{name}-{w}.ttf"))


def font(size, name="Baloo2", weight=700):
    f = skia.Font(typeface(name, weight), size)
    f.setEdging(skia.Font.Edging.kAntiAlias)
    f.setSubpixel(True)
    return f


def text_width(s, f):
    return f.measureText(s)


def draw_text(canvas, s, x, y, size=48, color="#ffffff", name="Baloo2", weight=700, align="center",
              outline=None, ow=0, shadow=None, a=255):
    f = font(size, name, weight)
    w = f.measureText(s)
    if align == "center":
        x -= w / 2
    elif align == "right":
        x -= w
    blob = skia.TextBlob.MakeFromString(s, f)
    if shadow:
        p = fill(shadow, int(a * 0.45))
        p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, size * 0.06))
        canvas.drawTextBlob(blob, x + size * 0.04, y + size * 0.07, p)
    if outline:
        p = stroke(outline, ow, a)
        canvas.drawTextBlob(blob, x, y, p)
    canvas.drawTextBlob(blob, x, y, fill(color, a))
    return w


# ---------------------------------------------------------------- surfaces
def surface(w=W, h=H):
    return skia.Surface(w, h)


def save(surf, path):
    surf.makeImageSnapshot().save(path, skia.kPNG)


def to_array(surf):
    return surf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)


def ease(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def ease_out_back(t, s=1.6):
    t = max(0.0, min(1.0, t)) - 1
    return t * t * ((s + 1) * t + s) + 1


def lerp(a, b, t):
    return a + (b - a) * t
