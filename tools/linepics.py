"""Draw the one-line messages (script/en/lines.tsv) into their line sheets (memory card, controller calibration).

  python -X utf8 tools/linepics.py      -> work/pics/lines_en/<file> + previews
As a library: files() -> {"/DATA00/IMAGE040.TIX": bytes, "/SYSTEM/ADJUST.TIX": bytes}

Each sheet is 240x252 4-bit, one message per row: rows found from the Japanese (bands of lit pixels, 10 px high,
12 px apart). Each English line is drawn left-aligned in its row, CabinCondensed-Bold 11 px, shrunk (down to 9 px)
until it fits the width of the Japanese line it replaces (the game may show only that much).
"""
import collections
import csv
import os
import sys

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paths
import tixblock
import tixput

FONT = os.path.join(paths.ROOT, "tools", "fonts", "CabinCondensed-Bold.ttf")
OUT = os.path.join(paths.ROOT, "work", "pics", "lines_en")
S = 4


def rows(img):
    g = img.convert("L")
    px, (w, h) = g.load(), g.size
    lit = [y for y in range(h) if max(px[x, y] for x in range(w)) > 60]
    bands, s, p = [], lit[0], lit[0]
    for y in lit[1:]:
        if y > p + 1:
            bands.append((s, p))
            s = y
        p = y
    bands.append((s, p))
    out = []
    for a, z in bands:
        cols = [x for x in range(w) if max(px[x, y] for y in range(a, z + 1)) > 60]
        out.append((a, z, cols[-1] + 1))
    return out


def entries():
    out = collections.defaultdict(dict)
    with open(os.path.join(paths.ROOT, "script", "en", "lines.tsv"), encoding="utf8") as f:
        for r in csv.DictReader((l for l in f if not l.startswith("#")), delimiter="\t"):
            out[(r["file"], int(r["block"]))][int(r["row"])] = r["english"]
    return out


def draw(d0, block, texts):
    orig = tixblock.render(d0, block)
    W, H = orig.size
    bands = rows(orig)
    img = orig.copy()
    big = Image.new("L", (W * S, H * S), 0)
    d = ImageDraw.Draw(big)
    sizes = {}
    for r, t in texts.items():
        a, z, width = bands[r]
        for px in (11, 10, 9):
            f = ImageFont.truetype(FONT, px * S)
            if f.getlength(t) / S <= width:
                break
        else:
            raise SystemExit(f"block {block} row {r}: '{t}' wider than {width} px")
        sizes[r] = px
        top = f.getbbox("Hg")[1] / S          # put the letters' top at the band's top
        d.text((1 * S, (a - top + (11 - px) * 0.5) * S), t, font=f, fill=255)
        img.paste((0, 0, 0), (0, a, W, z + 1))
    small = big.resize((W, H), Image.LANCZOS)
    p, sp = img.load(), small.load()
    for r in texts:
        a, z, _ = bands[r]
        for y in range(a, z + 1):
            for x in range(W):
                if sp[x, y]:
                    p[x, y] = (sp[x, y],) * 3
    return img, sizes


def files(log=print):
    out, prev = {}, {}
    for (f, block), texts in sorted(entries().items()):
        key = "/" + f
        src = open(os.path.join(paths.DISCDIR, f), "rb").read()
        img, sizes = draw(src, block, texts)
        out[key] = tixput.put(out.get(key, src), block, img)
        prev[f"{os.path.basename(f)[:-4]}_b{block}"] = img
        log(f"{f} block {block}: {len(texts)} lines, sizes {sorted(set(sizes.values()))}")
    return out, prev


def main():
    os.makedirs(OUT, exist_ok=True)
    fs, prev = files()
    for k, v in fs.items():
        open(os.path.join(OUT, os.path.basename(k)), "wb").write(v)
    sh = Image.new("RGB", (3 * 724, 760), "gray")
    for i, (n, im) in enumerate(sorted(prev.items())):
        sh.paste(im.resize((720, 756), Image.NEAREST), (i * 724, 0))
    sh.save(os.path.join(OUT, "_sheet.png"))


if __name__ == "__main__":
    main()
