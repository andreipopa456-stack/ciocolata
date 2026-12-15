"""Real-photo windows ("ferestre foto"): free-licensed Wikimedia Commons photos shown next to the drawings,
popping in exactly on the spoken word. Drawn as an overlay on top of whatever shot is on screen, so a photo
can stay up across a cut. Sources and licenses: refferences/photos/photos.json, output/credits_sources.txt.
"""
import os, math, functools
import skia
from .gfx import ROOT, C, fill, stroke, rrect, draw_text, blurred, ease, ease_out_back, font

PHOTOS = os.path.join(ROOT, "refferences", "photos")

# key: (line, word, seconds on screen, centre x, centre y, width, tilt, caption, credit, crop(l,t,r,b), blur)
CUES = {
    "accra": (13, "clădiri", 6.0, 340, 330, 440, -2, "Accra, capitala Ghanei",
              "Foto: Synth85, CC BY-SA 4.0", (0, 0.05, 1, 0.95), 1.6),
    "quito": (29, "Quito", 6.2, 1650, 270, 440, 2, "Quito, în Munții Anzi",
              "Foto: Cayambe, CC BY-SA 3.0", (0, 0.08, 1, 0.92), 0),
    "chimborazo": (29, "Chimborazo", 6.0, 390, 290, 470, -2, "Vulcanul Chimborazo",
                   "Foto: Ljuba brank, CC BY-SA 3.0", (0, 0, 1, 0.9), 0),
    "tree": (38, "arborele", 6.5, 300, 360, 400, -2, "Arbore de cacao adevărat",
             "Foto: Luisovalles, CC BY 3.0", (0, 0.1, 1, 0.75), 0),
    "flowers": (40, "florile", 6.0, 1440, 520, 620, 2, "Flori de cacao, direct pe trunchi",
                "Foto: Kakkara, CC BY-SA 3.0", (0, 0, 1, 1), 0),
    "trunk_pods": (42, "Tot", 6.5, 380, 330, 450, -2, "Fructe crescute pe trunchi",
                   "Foto: Hanay, CC BY-SA 4.0", (0, 0, 1, 1), 0),
    "pod_colors": (45, "verde", 5.5, 1560, 815, 470, 2, "Fructe de mai multe culori",
                   "Foto: Sannidhishetty, CC BY-SA 4.0", (0, 0, 1, 1), 0),
    "pod_open": (46, "pulpă", 6.5, 330, 470, 480, -2, "Boabe în pulpă albă",
                 "Foto: Keith Weller, USDA, domeniu public", (0, 0, 1, 1), 0),
    "ferment": (58, "frunze", 7.0, 1520, 360, 520, 2, "Boabe sub frunze de bananier",
                "Foto: Scot Nelson, CC0", (0, 0, 1, 1), 0),
    "drying": (59, "întindem", 6.0, 420, 330, 460, -2, "Boabe la uscat, la soare",
               "Foto: Irene Scott / AusAID, CC BY 2.0", (0, 0.05, 1, 0.95), 0),
    "port": (63, "macarale", 6.0, 1670, 560, 400, 2, "Port cu macarale și containere",
             "Foto: Guillaume Baviere, CC BY 2.0", (0, 0.1, 1, 0.9), 1.6),
}


@functools.lru_cache(None)
def image(key):
    return skia.Image.open(os.path.join(PHOTOS, key + ".jpg"))


@functools.lru_cache(None)
def anchor(key):
    from .director import Ctx
    line, word = CUES[key][0], CUES[key][1]
    return Ctx(0).at(line, word)


def photo_window(c, key, k, x, y, w, tilt, caption, credit, crop, blur, alpha=1.0):
    """k: 0..1 pop-in scale. The photo sits in a white frame with the caption under it (polaroid)."""
    img = image(key)
    l, t, r, b = crop
    src = skia.Rect(l * img.width(), t * img.height(), r * img.width(), b * img.height())
    h = w * src.height() / src.width()
    pad, capb = 14, 62
    c.save()
    c.translate(x, y)
    c.rotate(tilt)
    c.scale(k, k)
    fw, fh = w + 2 * pad, h + pad + capb
    x0, y0 = -fw / 2, -fh / 2
    a = int(255 * alpha)
    c.drawPath(rrect(x0 + 8, y0 + 12, fw, fh, 12), blurred("#2b160c", 14, int(110 * alpha)))
    c.drawPath(rrect(x0, y0, fw, fh, 12), fill("#fffaf0", a))
    dst = skia.Rect(x0 + pad, y0 + pad, x0 + pad + w, y0 + pad + h)
    p = skia.Paint(AntiAlias=True)
    p.setAlphaf(alpha)
    if blur:
        p.setImageFilter(skia.ImageFilters.Blur(blur, blur))
    c.save()
    c.clipRRect(skia.RRect.MakeRectXY(dst, 6, 6), doAntiAlias=True)
    c.drawImageRect(img, src, dst, skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear), p)
    # credit on a soft strip at the bottom of the photo
    c.drawRect(skia.Rect(dst.left(), dst.bottom() - 26, dst.right(), dst.bottom()), fill("#000000", int(90 * alpha)))
    draw_text(c, credit, dst.right() - 8, dst.bottom() - 8, 15, "#ffffff", name="Nunito", weight=700, align="right",
              a=int(230 * alpha))
    c.restore()
    c.drawPath(rrect(dst.left(), dst.top(), w, h, 6), stroke("#d8c8a8", 1.5, a))
    # "real photo" tag + caption
    tag = rrect(x0 - 6, y0 - 16, 150, 36, 18)
    c.drawPath(tag, fill("#c0392b", a))
    draw_text(c, "FOTO REALĂ", x0 + 69, y0 + 9, 20, "#ffffff", weight=800, a=a)
    size = 34
    while size > 18 and font(size, "Baloo2", 800).measureText(caption) > fw - 28:
        size -= 1
    draw_text(c, caption, 0, y0 + pad + h + 44, size, "#5a3320", weight=800, a=a)
    c.restore()


def draw_photos(c, ctx):
    for key, (line, word, dur, x, y, w, tilt, cap, cred, crop, blur) in CUES.items():
        t0 = anchor(key)
        dt = ctx.T - t0
        if dt < 0 or dt > dur:
            continue
        k = ease_out_back(min(1.0, dt / 0.45))
        alpha = 1.0 if dt < dur - 0.4 else max(0.0, (dur - dt) / 0.4)
        if dt > dur - 0.4:
            k = 1.0 - 0.15 * ease(1 - alpha)
        photo_window(c, key, max(0.01, k), x, y, w, tilt, cap, cred, crop, blur, alpha)
