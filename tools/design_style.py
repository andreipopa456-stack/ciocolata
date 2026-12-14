"""Style guide page -> output/design/00_style_guide.png"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import skia
from film.gfx import *
from film.world import *

OUT = os.path.join(ROOT, "output", "design")
WORLDS = [("România", ["#1e3354", "#3e6a9a", "#a9c7e3", "#f4f7fb", "#ffcf7a", "#e8964a"]),
          ("Ghana", ["#f6b73c", "#ef8a2a", "#d6542b", "#5aa83a", "#2f7a3a", "#fff0c8"]),
          ("Ecuador", ["#173f2c", "#2f7a4a", "#7fbf6a", "#3f6fa8", "#a9c9e6", "#f2f4f6"]),
          ("Plantația", ["#1f4a2a", "#4f8a3a", "#a8c94a", "#e8b72a", "#d8642a", "#8a3a6a"]),
          ("Fabrica (Belgia)", ["#f6f6f2", "#d3d9df", "#8e99a4", "#4a5560", "#6b3a1e", "#3a1d10"]),
          ("Tema ciocolată", ["#3a1d10", "#6b3a1e", "#a0612f", "#d39a5a", "#f1d3a6", "#fff3dc"])]

s = surface(); c = s.getCanvas()
c.clear(C("#f3ead9"))
c.drawRect(skia.Rect(0, 0, W, 96), fill("#5a3320"))
c.drawRect(skia.Rect(0, 96, W, 102), fill("#c8873f"))
draw_text(c, "Ghid de stil – Călătorie în lumea ciocolatei", 48, 66, 52, "#fff3dc", align="left", weight=800)
# palettes
draw_text(c, "Culorile lumilor", 48, 150, 32, "#8a4b22", align="left", name="Nunito", weight=900)
for i, (name, cols) in enumerate(WORLDS):
    y = 175 + i * 62
    draw_text(c, name, 48, y + 36, 26, "#5a3320", align="left", name="Nunito", weight=800)
    for k, col in enumerate(cols):
        c.drawRoundRect(skia.Rect(290 + k * 54, y, 290 + k * 54 + 46, y + 46), 10, 10, fill(col))
        c.drawRoundRect(skia.Rect(290 + k * 54, y, 290 + k * 54 + 46, y + 46), 10, 10, stroke("#5a3320", 2))
# typography
y = 580
draw_text(c, "Litere", 48, y, 32, "#8a4b22", align="left", name="Nunito", weight=900)
draw_text(c, "Titluri: Baloo 2 – Fermentarea", 48, y + 60, 46, "#3a1d10", align="left", weight=800)
draw_text(c, "Etichete: Nunito – ă â î ș ț Ă Â Î Ș Ț", 48, y + 112, 36, "#3a1d10", align="left", name="Nunito", weight=800)
draw_text(c, "Puține cuvinte, litere mari, pe ecran destul timp.", 48, y + 158, 28, "#6b4a35", align="left", name="Nunito", weight=700)
# labels / arrows / badges
label_pill(c, "boabe de cacao", 190, y + 240, 40)
arrow(c, 360, y + 240, 520, y + 240, progress=1.0)
step_badge(c, 3, 580, y + 240)
label_pill(c, "masă de cacao", 760, y + 240, 40, bg="#3a1d10", color="#fff3dc", border="#d39a5a")
# flags
draw_text(c, "Steaguri (după facts.md)", 960, 150, 32, "#8a4b22", align="left", name="Nunito", weight=900)
for i, (code, name) in enumerate((("RO", "România"), ("GH", "Ghana"), ("EC", "Ecuador"), ("BE", "Belgia"))):
    x = 1000 + i * 225
    draw_flag(c, code, x, 210, 150, t=0.6 + i, wave=0.6, pole=True, pole_h=150)
    draw_text(c, name, x + 70, 400, 26, "#5a3320", name="Nunito", weight=800)
# globe + map
draw_globe(c, 1100, 600, 120, lon0=10, lat0=12, equator=1.0, tropics=1.0, t=0, highlight=(("ROU", "#d33a2c", 1.0),))
m = WorldMap(1300, 450, 560, 330)
cam = (-30, 15, 1.3)
m.draw(c, cam, highlight=(("ROU", "#e8964a", 1), ("GHA", "#5aa83a", 1), ("ECU", "#3f6fa8", 1), ("BEL", "#6b3a1e", 1)))
for rt, col in ((ROUTE_RO_GH, "#c0392b"), (ROUTE_GH_EC, "#c0392b"), (ROUTE_SHIP, "#1f4e8a")):
    m.route(c, rt, cam, 1.0, color=col)
# stamps
for i, (n, col) in enumerate((("România", "#1f4e8a"), ("Ghana", "#2f7a3a"), ("Ecuador", "#b0302a"), ("Belgia", "#6b3a1e"))):
    passport_stamp(c, n, 1060 + i * 150, 900, 130, appear=1.0, rot=-14 + i * 9, color=col)
# progress bar
progress_bar(c, 2, x=40, y=980, w=880)
apply_grain(c)
save(s, os.path.join(OUT, "00_style_guide.png"))
print("ok")
