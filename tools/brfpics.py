"""Draw the English mission briefing pages (script/en/briefings.txt) into the briefing pictures.

  python -X utf8 tools/brfpics.py            -> work/pics/brf_en/IMGMSNnn.TIX (+ PNG previews and _sheet*.png)
As a library: files() -> {"/DATA00/BRF/IMGMSNnn.TIX": bytes} for tools/build_disc.py

Each page is a 176x194 4-bit picture (16 greys, white on transparent black). The original top (header, MISSION CODE
line, English mission codename) and footer stay; the rest is cleared and our text drawn with CabinCondensed-Bold,
rendered 4x larger and scaled down (smooth greys), inside x 14..162 (the game's frame hides the left edge).
Body text shrinks (11 -> 9 px) until the page fits above the footer (y 167).
"""
import os
import re
import sys

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paths
import tix
import tixblock
import tixput

FONT = os.path.join(paths.ROOT, "tools", "fonts", "CabinCondensed-Bold.ttf")
SRC = os.path.join(paths.DISCDIR, "DATA00", "BRF")
OUT = os.path.join(paths.ROOT, "work", "pics", "brf_en")
X0, X1, BOTTOM, CLEAR = 14, 162, 167, 171   # text above BOTTOM; old text cleared up to CLEAR (footer 171-175)
TOP = {"code": 32, "name": 45}
S = 4
HANG = re.compile(r"^((?:AD)?\d{4}: )")          # "2047: ..." lines: continuation under the text


def pages():
    out, cur = [], None
    for line in open(os.path.join(paths.ROOT, "script", "en", "briefings.txt"), encoding="utf8"):
        line = line.rstrip("\n")
        if line.startswith("== "):
            f, b, mode = line[3:].split()
            cur = {"file": f, "block": int(b), "mode": mode, "lines": []}
            out.append(cur)
        elif cur is not None:
            cur["lines"].append(line)
    for p in out:            # drop trailing empty lines
        while p["lines"] and not p["lines"][-1].strip():
            p["lines"].pop()
    return out


def font(px):
    return ImageFont.truetype(FONT, px * S)


def wrap(text, f, width, indent=0):
    """-> list of (x offset, text); hanging indent for 'label: value' lines."""
    lead = len(text) - len(text.lstrip(" "))
    text = text.strip()
    x0 = indent + f.getlength(" " * lead) / S
    m = HANG.match(text)
    hang = x0 + (f.getlength(m.group(1)) / S if m else 0)
    lines, cur, x = [], "", x0
    for w in text.split(" "):
        t = (cur + " " + w) if cur else w
        if f.getlength(t) / S <= width - x:
            cur = t
        else:
            lines.append((x, cur))
            cur, x = w, hang
    lines.append((x, cur))
    return lines


def layout(page, body):
    """-> list of draw ops (kind, x, y, text/box) and the final y."""
    ft, fb, fs = font(13), font(body), font(8)
    y = TOP[page["mode"]]
    ops = []
    last_small = None
    for ln in page["lines"]:
        if ln.startswith("at "):
            y = int(ln[3:])
        elif ln.startswith("keep "):
            box = tuple(map(int, ln[5:].split()))
            pos = (last_small[0], last_small[1] + 1) if last_small else (box[0], box[1])
            ops.append(("keep", pos, box))
        elif not ln.strip():
            y += 4
        elif ln.startswith("# "):
            f = ft
            for px in (13, 12, 11):          # titles shrink to fit the width
                f = font(px)
                if f.getlength(ln[2:]) / S <= X1 - X0:
                    break
            ops.append(("text", X0, y, ln[2:], f))
            y += 15
            last_small = None
        elif ln.startswith("~ "):
            t = ln[2:]
            lead = len(t) - len(t.lstrip(" "))
            x = X0 + fs.getlength(" " * lead) / S
            ops.append(("text", x, y, t.strip(), fs))
            last_small = (int(x + fs.getlength(t.strip()) / S) + 3, y + 1)
            y += 9
        else:
            for x, t in wrap(ln, fb, X1 - X0):
                ops.append(("text", X0 + x, y, t, fb))
                y += body + 1.4
            last_small = None
    return ops, y


def draw(page, d0):
    _, bl, _ = tix.blocks(d0)
    orig = tixblock.render(d0, page["block"])
    W, H = orig.size
    for body in (11, 10, 9):
        ops, end = layout(page, body)
        if end <= BOTTOM:
            break
    else:
        raise SystemExit(f"{page['file']} {page['block']}: text too long (ends at y {end:.0f})")
    big = Image.new("L", (W * S, H * S), 0)
    d = ImageDraw.Draw(big)
    for op in ops:
        if op[0] == "text":
            _, x, y, t, f = op
            d.text((x * S, y * S), t, font=f, fill=255)
    small = big.resize((W, H), Image.LANCZOS)
    img = orig.copy()
    top = TOP[page["mode"]]
    img.paste((0, 0, 0), (0, top, W, CLEAR))
    px, sp = img.load(), small.load()
    for y in range(top, CLEAR):
        for x in range(W):
            v = sp[x, y]
            if v:
                px[x, y] = (v, v, v)
    for op in ops:
        if op[0] == "keep":
            _, pos, box = op
            img.paste(orig.crop(box), pos)
    return img, body


def files(log=print):
    out, prev = {}, {}
    for page in pages():
        name = page["file"] + ".TIX"
        if name not in out:
            out[name] = open(os.path.join(SRC, name), "rb").read()
        img, body = draw(page, open(os.path.join(SRC, name), "rb").read())
        out[name] = tixput.put(out[name], page["block"], img)
        prev[f"{page['file']}_b{page['block']:02d}"] = img
        log(f"{page['file']} block {page['block']}: body {body} px")
    return {"/DATA00/BRF/" + k: v for k, v in out.items()}, prev


def main():
    os.makedirs(OUT, exist_ok=True)
    fs, prev = files()
    for k, v in fs.items():
        open(os.path.join(OUT, os.path.basename(k)), "wb").write(v)
    names = sorted(prev)
    for n in names:
        prev[n].save(os.path.join(OUT, n + ".png"))
    for s in range(0, len(names), 8):
        sh = Image.new("RGB", (4 * 356, 2 * 404), "gray")
        d = ImageDraw.Draw(sh)
        for k, n in enumerate(names[s:s + 8]):
            x, y = k % 4 * 356, k // 4 * 404
            sh.paste(prev[n].resize((352, 388), Image.NEAREST), (x, y + 14))
            d.text((x + 2, y), n, fill="yellow")
        sh.save(os.path.join(OUT, f"_sheet{s // 8}.png"))
    print(len(names), "pages,", len(fs), "files")


if __name__ == "__main__":
    main()
