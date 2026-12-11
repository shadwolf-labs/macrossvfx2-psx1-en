"""Put the English "Personal Data" joke (script/en/personal.txt) into DATA00/DEMO/DEMO00_2.TIX picture 0.

  python -X utf8 tools/personalpic.py   -> work/pics/personal_en/ (TIX + preview)
As a library: files() -> {"/DATA00/DEMO/DEMO00_2.TIX": bytes}

The picture is 320x240, 8-bit. The joke is tiny blue-grey text (about 4-5 px high) on a light grey panel:
years at x 44, text at x 62, entries at y 157/166/175/189/202, second lines 5 px lower. We clear the old text
(pixels bluer than the panel) to the panel grey and draw the English at the same places, blended by coverage.
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paths
import tixblock
import tixput

FONT = os.path.join(paths.ROOT, "tools", "fonts", "CabinCondensed-Bold.ttf")
SRC = os.path.join(paths.DISCDIR, "DATA00", "DEMO", "DEMO00_2.TIX")
OUT = os.path.join(paths.ROOT, "work", "pics", "personal_en")
BG, FG = (216, 208, 208), (160, 152, 200)
TOPS = [157, 166, 175, 189, 202]
X_YEAR, X_TEXT, X_END, PITCH = 44, 62, 214, 5
S = 8


def entries():
    out = []
    for ln in open(os.path.join(paths.ROOT, "script", "en", "personal.txt"), encoding="utf8"):
        if ln.strip() and not ln.startswith("#"):
            out.append(ln.rstrip("\n").split("\t"))
    return out


def draw(d0):
    img = tixblock.render(d0, 1).convert("RGB")
    W, H = img.size
    p = img.load()
    band = img.crop((40, 211, 216, 219))            # clean panel texture below the text, tiled over it
    for y in range(154, 211, 8):
        img.paste(band.crop((0, 0, 176, min(8, 211 - y))), (40, y))
    big = Image.new("L", (W * S, H * S), 0)
    d = ImageDraw.Draw(big)
    f = ImageFont.truetype(FONT, int(6 * S))
    cap = f.getbbox("H")[1]
    for top, e in zip(TOPS, entries()):
        d.text((X_YEAR * S, top * S - cap), e[0], font=f, fill=255)
        for i, t in enumerate(e[1:]):
            w = f.getlength(t) / S
            if X_TEXT + w > X_END:
                raise SystemExit(f"{e[0]}: '{t}' too wide ({w:.0f} px)")
            d.text((X_TEXT * S, (top + i * PITCH) * S - cap), t, font=f, fill=255)
    small = big.resize((W, H), Image.LANCZOS).load()
    for y in range(150, 216):
        for x in range(40, 220):
            a = min(255, small[x, y] * 1.3) / 255
            if a > 0.08:
                c = p[x, y]
                p[x, y] = tuple(round(c[i] * (1 - a) + FG[i] * a) for i in range(3))
    return img


def files(log=print):
    d = open(SRC, "rb").read()
    img = draw(d)
    return {"/DATA00/DEMO/DEMO00_2.TIX": tixput.put(d, 1, img)}, img


def main():
    os.makedirs(OUT, exist_ok=True)
    fs, img = files()
    open(os.path.join(OUT, "DEMO00_2.TIX"), "wb").write(fs["/DATA00/DEMO/DEMO00_2.TIX"])
    img.save(os.path.join(OUT, "pic0.png"))
    img.crop((20, 145, 300, 225)).resize((1120, 320), Image.NEAREST).save(os.path.join(OUT, "_zoom.png"))
    import tixblock as tb
    tb.render(fs["/DATA00/DEMO/DEMO00_2.TIX"], 1).crop((20, 145, 300, 225)).resize((1120, 320), Image.NEAREST).save(os.path.join(OUT, "_zoom_tix.png"))


if __name__ == "__main__":
    main()
