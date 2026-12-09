"""Survey: find runs of Shift-JIS text (>= MIN double-byte chars) in every extracted disc file.
  python -X utf8 -I tools/sjisruns.py [MIN] > work/sjisruns.txt
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paths

MIN = int(sys.argv[1]) if len(sys.argv) > 1 else 4
SKIP = (".XA", ".STR", ".TIX", ".TIM", ".TMD", ".MOD", ".PAC")


def runs(d):
    i, n = 0, len(d)
    while i < n - 1:
        j, cnt = i, 0
        while j < n - 1:
            a, b = d[j], d[j + 1]
            if (0x81 <= a <= 0x9F or 0xE0 <= a <= 0xEA) and (0x40 <= b <= 0xFC and b != 0x7F):
                j += 2; cnt += 1
            elif 0x20 <= a < 0x7F and cnt:
                j += 1
            else:
                break
        if cnt >= MIN:
            try:
                yield i, d[i:j].decode("cp932")
            except UnicodeDecodeError:
                pass
            i = j
        else:
            i += 1


for root, _, files in os.walk(paths.DISCDIR):
    for f in sorted(files):
        if f.upper().endswith(SKIP):
            continue
        p = os.path.join(root, f)
        d = open(p, "rb").read()
        hits = list(runs(d))
        if hits:
            print(f"## {os.path.relpath(p, paths.DISCDIR)}  ({len(hits)} runs)")
            for o, s in hits:
                print(f"{o:06X}\t{s}")
