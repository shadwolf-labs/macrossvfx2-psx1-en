"""Put a picture back into a TIX file: replace the pixels of one block, using that picture's own palette (the
16- or 256-colour block just before it). Each pixel of the new picture becomes the nearest palette colour;
fully black pixels become the palette's transparent black when it has one (colour 0x0000).

  python -X utf8 tools/tixput.py IN.TIX BLOCK NEW.png OUT.TIX      (BLOCK = index as tools/tix.py lists it)
As a library: put(tix_bytes, block, PIL image) -> new tix bytes (same size: the picture keeps its size).
"""
import struct
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tix


def rgb(v):
    return ((v & 31) << 3, (v >> 5 & 31) << 3, (v >> 10 & 31) << 3)


def put(d, block, img):
    typ, bl, _ = tix.blocks(d)
    b, pal_b = bl[block], bl[block - 1]
    assert pal_b["h"] == 1 and pal_b["w"] in (16, 256), "no palette block before this picture"
    ncol = pal_b["w"]
    pal = struct.unpack(f"<{ncol}H", pal_b["data"][:ncol * 2])
    width = b["w"] * (4 if ncol == 16 else 2)
    assert img.size == (width, b["h"]), f"picture must be {width}x{b['h']}, is {img.size}"
    img = img.convert("RGB")
    clear = None
    clears = [i for i, v in enumerate(pal) if v == 0]
    if clears:   # the transparent entry the original picture uses most
        if ncol == 16:
            used = [c for byte in b["data"] for c in (byte & 15, byte >> 4)]
        else:
            used = list(b["data"])
        clear = max(clears, key=used.count)
    solid = [i for i, v in enumerate(pal) if v != 0]
    cache = {}

    def nearest(c):
        if c not in cache:
            if c == (0, 0, 0) and clear is not None:
                cache[c] = clear
            else:
                cache[c] = min(solid, key=lambda i: sum((a - z) ** 2 for a, z in zip(rgb(pal[i]), c)))
        return cache[c]

    px = img.load()
    out = bytearray()
    for y in range(b["h"]):
        if ncol == 16:
            for x in range(0, width, 2):
                out.append(nearest(px[x, y]) | nearest(px[x + 1, y]) << 4)
        else:
            out += bytes(nearest(px[x, y]) for x in range(width))
    assert len(out) == len(b["data"])
    o = b["off"] + 12
    return d[:o] + bytes(out) + d[o + len(out):]


if __name__ == "__main__":
    from PIL import Image
    src, block, png, dst = sys.argv[1:5]
    d = put(open(src, "rb").read(), int(block), Image.open(png))
    open(dst, "wb").write(d)
