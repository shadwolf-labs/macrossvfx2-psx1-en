"""Render chosen blocks of a TIX file to PNG with their own palette (the block before them).
  python -X utf8 tools/tixblock.py FILE.TIX OUT_PREFIX BLOCK [BLOCK ...]  -> OUT_PREFIX_<block>.png"""
import struct, sys, os
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tix


def render(d, k):
    _, bl, _ = tix.blocks(d)
    b, p = bl[k], bl[k - 1]
    n = p["w"]
    pal = struct.unpack(f"<{n}H", p["data"][:2 * n])
    c = lambda v: ((v & 31) << 3, (v >> 5 & 31) << 3, (v >> 10 & 31) << 3)
    w = b["w"] * (4 if n == 16 else 2)
    im = Image.new("RGB", (w, b["h"]))
    data = b["data"]
    im.putdata([c(pal[(data[y * b["w"] * 2 + x // 2] >> 4 * (x & 1)) & 15] if n == 16 else pal[data[y * b["w"] * 2 + x]])
                for y in range(b["h"]) for x in range(w)])
    return im


if __name__ == "__main__":
    d = open(sys.argv[1], "rb").read()
    for k in sys.argv[3:]:
        render(d, int(k)).save(f"{sys.argv[2]}_{int(k):03d}.png")
