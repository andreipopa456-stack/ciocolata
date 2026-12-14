import sys, glob, os
from PIL import Image, ImageDraw
files = sys.argv[2:]
out = sys.argv[1]
cols = 3
w, h = 640, 360
rows = (len(files) + cols - 1) // cols
o = Image.new("RGB", (cols * w, rows * (h + 22)), "white")
d = ImageDraw.Draw(o)
for i, f in enumerate(files):
    im = Image.open(f).convert("RGB").resize((w, h))
    x, y = (i % cols) * w, (i // cols) * (h + 22)
    o.paste(im, (x, y + 22))
    d.text((x + 6, y + 4), os.path.basename(f), fill="black")
o.save(out)
