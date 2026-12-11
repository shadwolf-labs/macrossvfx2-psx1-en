"""Check a test disc in DuckStation: power on, the same presses as tools/redux/plans/walk1.lua (START every 10 s
from 70 s to 160 s: title, new game, difficulty; then CIRCLE every 5 s from 175 s: briefing, fighter select ...),
window screenshots every few seconds (voice subtitles in story scene 1, briefing, mission 1).

    python -X utf8 -I tools/ds_check.py DISC.cue OUTDIR [--every SECONDS] [--from SECONDS] [--until SECONDS]
Opens a DuckStation window for a few minutes. Times are seconds of running (DuckStation runs at full speed).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ds_gdb

PRESSES = [(s + 0.5, "start") for s in range(70, 161, 10)]
PRESS_S = 0.15          # about the time a press takes (8 pad reads)


def main():
    a = sys.argv[1:]
    disc, out = a[0], a[1]
    every = float(a[a.index("--every") + 1]) if "--every" in a else 3.0
    until = float(a[a.index("--until") + 1]) if "--until" in a else 330
    start = float(a[a.index("--from") + 1]) if "--from" in a else 110
    presses = PRESSES + [(s, "circle") for s in range(175, int(until), 5)]
    shots = [start + k * every for k in range(int((until - start) / every) + 1)]
    events = sorted([(t, "press", b) for t, b in presses] + [(t, "shot", None) for t in shots])
    os.makedirs(out, exist_ok=True)
    with ds_gdb.Session(disc=disc) as g:
        now = 0.0
        for t, kind, b in events:
            if t > now:
                g.cont(t - now)
                now = t
            if kind == "press":
                g.pad(b, 8, 8)   # 2 reads a frame (both ports)
                now += PRESS_S
            else:
                g.shot(os.path.join(out, "d%05.1f.png" % t))
        print(len(shots), "shots in", out)


if __name__ == "__main__":
    main()
