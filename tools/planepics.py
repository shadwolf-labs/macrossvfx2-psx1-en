"""Draw the English plane descriptions (script/en/planes.tsv) into DATA00/IMAGE020.TIX (fighter select).

  python -X utf8 tools/planepics.py      -> work/pics/planes_en/IMAGE020.TIX + previews
As a library: files() -> {"/DATA00/IMAGE020.TIX": bytes}

Each is a 288x84 4-bit picture: small English header (plane name), Japanese blurb at x 11..127, y 13..67 (the game window shows only x 0..~136), English
ARMAMENT list from x 155, footer "United Nations Spacy Force". Only the blurb area (x 0..152, y 12..68) is redrawn:
CabinCondensed-Bold 10 px (9 px if it does not fit in 5 lines).
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paths
import tixblock
import tixput

FONT = os.path.join(paths.ROOT, "tools", "fonts", "CabinCondensed-Bold.ttf")
SRC = os.path.join(paths.DISCDIR, "DATA00", "IMAGE020.TIX")
OUT = os.path.join(paths.ROOT, "work", "pics", "planes_en")
X0, X1, Y0, Y1, CX = 11, 128, 15, 69, 153   # header y 9..14, footer from y 70
S = 4


def texts():
    out = {}
    for ln in open(os.path.join(paths.ROOT, "script", "en", "planes.tsv"), encoding="utf8"):
        if ln.startswith("#") or ln.startswith("block"):
            continue
        b, t = ln.rstrip("\n").split("\t")
        out[int(b)] = t
    return out


def wrap(t, f):
    lines, cur = [], ""
    for w in t.split():
        x = (cur + " " + w).strip()
        if f.getlength(x) / S <= X1 - X0:
            cur = x
        else:
            lines.append(cur)
            cur = w
    return lines + [cur]


def draw(d0, block, text):
    orig = tixblock.render(d0, block)
    W, H = orig.size
    for px, pitch in ((10, 10.6), (9, 9.6), (9, 9)):
        f = ImageFont.truetype(FONT, px * S)
        lines = wrap(text, f)
        if Y0 + len(lines) * pitch <= Y1 + 1.5:
            break
    else:
        raise SystemExit(f"block {block}: too long")
    big = Image.new("L", (W * S, H * S), 0)
    d = ImageDraw.Draw(big)
    for i, t in enumerate(lines):
        d.text((X0 * S, (Y0 - 2 + i * pitch) * S), t, font=f, fill=255)
    small = big.resize((W, H), Image.LANCZOS)
    img = orig.copy()
    img.paste((0, 0, 0), (0, Y0, CX, Y1 + 1))
    p, sp = img.load(), small.load()
    for y in range(Y0, Y1 + 1):
        for x in range(CX):
            if sp[x, y]:
                p[x, y] = (sp[x, y],) * 3
    return img, px, len(lines)


def files(log=print):
    d = open(SRC, "rb").read()
    prev = {}
    for b, t in sorted(texts().items()):
        img, px, n = draw(open(SRC, "rb").read(), b, t)
        d = tixput.put(d, b, img)
        prev[b] = img
        log(f"block {b}: {px} px, {n} lines")
    return {"/DATA00/IMAGE020.TIX": d}, prev


def main():
    os.makedirs(OUT, exist_ok=True)
    fs, prev = files()
    open(os.path.join(OUT, "IMAGE020.TIX"), "wb").write(fs["/DATA00/IMAGE020.TIX"])
    sh = Image.new("RGB", (2 * 580, 5 * 186), "gray")
    dr = ImageDraw.Draw(sh)
    for i, (b, im) in enumerate(sorted(prev.items())):
        x, y = i % 2 * 580, i // 2 * 186
        sh.paste(im.resize((576, 168), Image.NEAREST), (x, y + 14))
        dr.text((x + 2, y), f"block {b}", fill="yellow")
    sh.save(os.path.join(OUT, "_sheet.png"))


if __name__ == "__main__":
    main()
