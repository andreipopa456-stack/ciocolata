"""contact sheet: sheet.py out.png cols img1 img2 ..."""
import sys
from PIL import Image
out, cols, files = sys.argv[1], int(sys.argv[2]), sys.argv[3:]
ims = [Image.open(f) for f in files]
w, h = ims[0].size
rows = (len(ims) + cols - 1) // cols
s = Image.new("RGB", (w * cols, h * rows), "white")
for i, im in enumerate(ims):
    s.paste(im.resize((w, h)), ((i % cols) * w, (i // cols) * h))
s.save(out)
