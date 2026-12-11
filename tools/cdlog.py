"""Summarise a CD command log (tools/redux/plans/cdlog.lua): seeks (Setloc), filters (Setfilter: file/channel)
and reads, with the frame and the file each position falls in (work/list.txt); VOICE.XA positions also as
sector offset in the file.   python -X utf8 -I tools/cdlog.py captures/X/log.txt"""
import re
import sys

NAMES = {1: "Getstat", 2: "Setloc", 3: "Play", 6: "ReadN", 7: "MotorOn", 8: "Stop", 9: "Pause", 0xA: "Init",
         0xB: "Mute", 0xC: "Demute", 0xD: "Setfilter", 0xE: "Setmode", 0x1B: "ReadS", 0x13: "GetTN", 0x14: "GetTD",
         0x15: "SeekL", 0x16: "SeekP", 0x10: "GetlocL", 0x11: "GetlocP"}
files = []
for l in open("work/list.txt"):
    m = re.match(r"(?:FILE|XA)\s+lba=\s*(\d+) size=\s*(\d+)\s+(\S+);1", l)
    if m:
        files.append((int(m[1]), int(m[2]), m[3]))


def where(lba):
    for s, n, name in files:
        if s <= lba < s + (n + 2047) // 2048:
            return f"{name}+{lba - s}"
    return "?"


L = open(sys.argv[1]).read().splitlines()
last = None
for i, l in enumerate(L):
    if not l.startswith("HIT "):
        continue
    m = re.search(r"F(\d+) .*a0=(\w+) a1=(\w+)", l)
    c = int(m[2], 16) & 0xFF
    if c in (1, 0x10, 0x11, 0x13, 0x14):      # status polls
        continue
    mem = [int(x, 16) for x in L[i + 1].split()[1:]] if i + 1 < len(L) and L[i + 1].startswith("HITMEM") else []
    txt = NAMES.get(c, hex(c))
    if c == 2 and mem:
        b = lambda v: (v >> 4) * 10 + (v & 15)
        lba = b(mem[0]) * 4500 + b(mem[1]) * 75 + b(mem[2]) - 150
        txt += f" {lba} {where(lba)}"
    elif c == 0xD and mem:
        txt += f" file {mem[0]} channel {mem[1]}"
    elif c == 0xE and mem:
        txt += f" mode {mem[0]:#x}"
    if txt != last:
        print(f"F{m[1]:>6} {txt}")
    last = txt
