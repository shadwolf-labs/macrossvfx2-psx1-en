"""Contact sheet of screenshots: python -X utf8 tools/sheet.py OUT.png IMG... (5 per row, labelled, half size)."""
import os
import sys
from PIL import Image, ImageDraw

out, imgs = sys.argv[1], sys.argv[2:]
cols, w, h = 5, 320, 240
sheet = Image.new("RGB", (cols * w, ((len(imgs) + cols - 1) // cols) * (h + 14)), "gray")
d = ImageDraw.Draw(sheet)
for i, p in enumerate(imgs):
    im = Image.open(p).convert("RGB")
    im = im.resize((w, h))
    x, y = i % cols * w, i // cols * (h + 14)
    sheet.paste(im, (x, y + 14))
    d.text((x + 2, y + 1), os.path.basename(p), fill="white")
sheet.save(out)
