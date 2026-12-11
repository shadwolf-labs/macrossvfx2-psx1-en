"""Pictures of TIX files that have no palette block before them (their palette comes from elsewhere): render the
raw pixel numbers as greys, as 4-bit and as 8-bit pictures, to see whether they hold text.
  python -X utf8 tools/tixgrey.py [GLOB]  -> work/tixgrey/<file>_4.png / _8.png (one sheet per file and depth)
"""
import glob, os, sys
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paths, tix

OUT = os.path.join(paths.ROOT, "work", "tixgrey")


def sheet(ims, path):
    W = 1024
    x = y = rowh = 0
    place = []
    for im in ims:
        if x + im.width > W: x, y, rowh = 0, y + rowh + 4, 0
        place.append((x, y)); x += im.width + 4; rowh = max(rowh, im.height)
    s = Image.new("L", (W, y + rowh), 128)
    for im, xy in zip(ims, place): s.paste(im, xy)
    s.save(path)


os.makedirs(OUT, exist_ok=True)
pat = sys.argv[1] if len(sys.argv) > 1 else "**/*.TIX"
for p in sorted(glob.glob(os.path.join(paths.DISCDIR, pat), recursive=True)):
    d = open(p, "rb").read()
    try:
        _, bl, _ = tix.blocks(d)
    except AssertionError:
        continue
    name = os.path.relpath(p, paths.DISCDIR).replace("\\", "_").rsplit(".", 1)[0]
    i4, i8 = [], []
    prev = None
    for b in bl:
        if b["h"] == 1 and b["w"] in (16, 256):
            prev = b
            continue
        if prev is None and b["h"] > 1:
            data = b["data"]
            w4 = b["w"] * 4
            im = Image.new("L", (w4, b["h"]))
            im.putdata([((data[(y * b["w"] * 2) + x // 2] >> (4 * (x & 1))) & 15) * 17
                        for y in range(b["h"]) for x in range(w4) if (y * b["w"] * 2) + x // 2 < len(data)]
                       + [0] * 0)
            i4.append(im)
            im8 = Image.new("L", (b["w"] * 2, b["h"]))
            im8.putdata(list(data[:b["w"] * 2 * b["h"]]))
            i8.append(im8)
        prev = None
    if i4:
        sheet(i4, os.path.join(OUT, f"{name}_4.png"))
        sheet(i8, os.path.join(OUT, f"{name}_8.png"))
        print(name, len(i4))
