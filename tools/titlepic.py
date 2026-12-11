"""Title screen credit: "Translation by shadwolf-labs" in the title background DATA00/IMAGE011.TIX (a plain 16-bit
TIM 320x240 at VRAM 640,256). The title screen is 640 wide and shows this picture stretched to twice its width at
half brightness (checked against a VRAM dump, captures/title1), so the text is drawn at double width and squeezed
to half, in full white with a dark shadow. Bottom of the screen, under the menus, inside what a TV shows.
    python tools/titlepic.py   -> work/titlepic.png (preview as on screen)
"""
import os
import struct
import sys

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paths

FILE = "DATA00/IMAGE011.TIX"
TEXT = "Translation by shadwolf-labs"
FONT = os.path.join(paths.ROOT, "tools", "fonts", "CabinCondensed-Bold.ttf")
SIZE, Y = 12, 212             # font px, top line on screen (text ends ~line 224)
HEAD = 20                     # TIM header 8 + image block header 12


def pic(d):
    w, h = struct.unpack_from("<HH", d, 16)
    im = Image.new("RGB", (w, h))
    px = [struct.unpack_from("<H", d, HEAD + 2 * i)[0] for i in range(w * h)]
    im.putdata([((p & 31) << 3, ((p >> 5) & 31) << 3, ((p >> 10) & 31) << 3) for p in px])
    return im, px, w, h


def build(d):
    im, px, w, h = pic(d)
    big = Image.new("L", (2 * w, h), 0)                 # as on screen (640 wide)
    f = ImageFont.truetype(FONT, SIZE)
    dr = ImageDraw.Draw(big)
    tw = dr.textlength(TEXT, font=f)
    dr.text(((2 * w - tw) / 2, Y), TEXT, font=f, fill=255)
    txt = big.resize((w, h), Image.LANCZOS)              # squeezed into the picture
    sh = Image.new("L", (2 * w, h), 0)
    ImageDraw.Draw(sh).text(((2 * w - tw) / 2 + 2, Y + 1), TEXT, font=f, fill=255)
    sh = sh.resize((w, h), Image.LANCZOS)
    out = bytearray(d)
    for y in range(Y - 2, min(h, Y + SIZE + 6)):
        for x in range(w):
            a, s = txt.getpixel((x, y)) / 255, sh.getpixel((x, y)) / 255
            if a == 0 and s == 0:
                continue
            p = px[y * w + x]
            c = [(p >> k) & 31 for k in (0, 5, 10)]
            c = [v * (1 - 0.8 * s) for v in c]                    # shadow
            c = [round(v * (1 - a) + 31 * a) for v in c]          # white text
            c = [max(1, min(31, v)) for v in c]                   # never 0 (= transparent)
            struct.pack_into("<H", out, HEAD + 2 * (y * w + x), c[0] | c[1] << 5 | c[2] << 10 | (p & 0x8000))
    return bytes(out)


def files(log=print):
    d = open(os.path.join(paths.DISCDIR, *FILE.split("/")), "rb").read()
    assert struct.unpack_from("<IIIHHHH", d, 0)[:1] == (0x10,) and struct.unpack_from("<HHHH", d, 12) == (640, 256, 320, 240)
    new = build(d)
    log("title credit: %s" % FILE)
    return {"/" + FILE: new}


if __name__ == "__main__":
    new = files()["/" + FILE]
    im, _, w, h = pic(new)
    im = im.resize((2 * w, h), Image.NEAREST).point(lambda v: v // 2)
    im.save(os.path.join(paths.ROOT, "work", "titlepic.png"))
