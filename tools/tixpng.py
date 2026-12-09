"""Render every picture of every TIX/TIM file to PNG (work/tix/<dir>_<file>_<n>.png) + one contact sheet per file.
Palette = the 16- or 256-colour block just before the picture (its width gives the depth).
  python -X utf8 tools/tixpng.py [GLOB]
"""
import glob, os, struct, sys
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paths, tix

OUT = os.path.join(paths.ROOT, "work", "tix")


def c16(v, black_transparent=False):
    r, g, b = (v & 31) << 3, (v >> 5 & 31) << 3, (v >> 10 & 31) << 3
    return (r, g, b)


def pics(d):
    typ = struct.unpack_from("<H", d, 4)[0]
    if typ in (2, 8, 9):   # standard TIM
        o, clut = 8, None
        if typ & 8:
            ln = struct.unpack_from("<I", d, o)[0]
            _, _, _, cw, ch = struct.unpack_from("<IHHHH", d, o)
            clut = [struct.unpack_from("<H", d, o + 12 + 2 * i)[0] for i in range(cw)]
            o += ln
        ln, x, y, w, h = struct.unpack_from("<IHHHH", d, o)
        bpp = {2: 16, 8: 4, 9: 8}[typ]
        yield (x, y), bpp, w, h, d[o + 12:o + ln], clut
        return
    _, bl, _ = tix.blocks(d)
    clut = None
    for b in bl:
        if b["h"] == 1 and b["w"] in (16, 256):
            clut = [struct.unpack_from("<H", b["data"], 2 * i)[0] for i in range(b["w"])]
            continue
        bpp = 16 if clut is None else (4 if len(clut) == 16 else 8)
        yield (b["x"], b["y"]), bpp, b["w"], b["h"], b["data"], clut
        clut = None


def image(bpp, w, h, data, clut):
    pw = w * 16 // bpp
    im = Image.new("RGB", (pw, h))
    px = im.load()
    for yy in range(h):
        for xx in range(pw):
            if bpp == 16:
                o = (yy * w + xx) * 2
                if o + 2 > len(data): continue
                v = struct.unpack_from("<H", data, o)[0]
            elif bpp == 8:
                o = yy * w * 2 + xx
                if o >= len(data): continue
                v = clut[data[o]]
            else:
                o = yy * w * 2 + xx // 2
                if o >= len(data): continue
                v = clut[(data[o] >> (4 * (xx & 1))) & 15]
            px[xx, yy] = c16(v)
    return im


def main():
    os.makedirs(OUT, exist_ok=True)
    pat = sys.argv[1] if len(sys.argv) > 1 else "**/*.TI[XM]"
    for p in sorted(glob.glob(os.path.join(paths.DISCDIR, pat), recursive=True)):
        d = open(p, "rb").read()
        name = os.path.relpath(p, paths.DISCDIR).replace("\\", "_").rsplit(".", 1)[0]
        ims = []
        for n, (xy, bpp, w, h, data, clut) in enumerate(pics(d)):
            im = image(bpp, w, h, data, clut)
            im.save(os.path.join(OUT, f"{name}_{n:02d}.png"))
            ims.append(im)
        if not ims: continue
        W = min(1024, max(1024, max(i.width for i in ims)))
        x = y = rowh = 0
        place = []
        for im in ims:
            if x + im.width > W: x, y, rowh = 0, y + rowh + 4, 0
            place.append((x, y)); x += im.width + 4; rowh = max(rowh, im.height)
        sheet = Image.new("RGB", (W, y + rowh), (255, 0, 255))
        for im, xy in zip(ims, place): sheet.paste(im, xy)
        sheet.save(os.path.join(OUT, f"_sheet_{name}.png"))
        print(name, len(ims))


main()
