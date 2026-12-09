"""TIX picture files (VF-X2): u32 0x10, u16 type, u16 block count, then blocks
{u32 len (incl. 12-byte head), u16 x, u16 y, u16 w, u16 h, data} = VRAM uploads (palettes and pictures).
  python -X utf8 -I tools/tix.py FILE...      list blocks
"""
import struct, sys


def blocks(d):
    magic, typ, n = struct.unpack_from("<IHH", d, 0)
    assert magic == 0x10, hex(magic)
    o, out = 8, []
    for _ in range(n):
        ln, x, y, w, h = struct.unpack_from("<IHHHH", d, o)
        out.append(dict(off=o, len=ln, x=x, y=y, w=w, h=h, data=d[o + 12:o + ln]))
        o += ln
    return typ, out, o


if __name__ == "__main__":
    for p in sys.argv[1:]:
        d = open(p, "rb").read()
        typ, bl, end = blocks(d)
        print(f"== {p} type {typ} blocks {len(bl)} end {end:X}/{len(d):X}")
        for b in bl:
            print(f"  {b['off']:06X} len {b['len']:6X} vram ({b['x']},{b['y']}) {b['w']}x{b['h']}")
