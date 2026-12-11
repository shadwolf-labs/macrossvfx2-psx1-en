r"""Subtitles for every voice clip (VOICE.XA; script/en/voices.tsv), drawn by the game while the clip plays.

  python -X utf8 tools/voicesubs.py      -> sizes; as a library: files(exe) -> {"/SYSTEM/SUBTITLE.BIN": ..., exe}

How the game plays voices (NOTES.md "Voices"): $8004E6EC(clip) starts clip `clip` of the table at $800772DC;
while it plays, the player state word $8008422C is 2, the clip number is at $80084260 (gp+0x14AC) and the number of
CD sectors read since the clip's start position at $8008427C (gp+0x14C8; 150 sectors = 1 s at double speed). The
start position is the clip's start*150 - 37 sectors, the same point our cut WAVs (tools/voiceclips.py) start at,
so the cue times of voices.tsv (seconds from the WAV start) * 150 are compared with that counter directly. This
follows the audio itself, whatever the seek time or CD drive.

Where things live:
- SYSTEM/SUBTITLE.BIN (new file): code + font + cue tables + texts + picture buffers, loaded to BASE ($801E1000),
  RAM that nothing in the program or the stage code uses (the program's fixed memory areas end at $801E0A24; no
  heap; stack from $801FFFF0 down; NOTES.md "Free memory").
- Resident stubs in libgpu debug messages (printed only at debug level >= 2; the game keeps 0):
  LOADHOOK $80082674 ("ClearOTag(".."PutDispEnv(..)\n", 144 bytes), SUBDRAW $800825BC ("SetGrapQue(".."DrawSync(..)\n").

Hooks:
  $80019424  module loader `jal $8004D9A0` (read file a0 to a1) -> LOADHOOK: if BASE does not hold our file (magic),
             read \SYSTEM\SUBTITLE.BIN;1 there first (the game's own synchronous reader), then the module as before.
             Every stage change passes here; the first is at boot, before any voice.
  $8001A824  frame end `jal DrawOTag` (after DrawSync, VSync, GsSwapDispBuff) -> SUBDRAW: if BASE holds our file,
             its DRAW: the game's DrawOTag first; then, if a clip plays and one of its cues is due: render the line
             (once) into a 4-bit 256x22 picture; StoreImage the VRAM strip (TVX, TVY) 64x23 to SAVE, LoadImage our
             picture (+ palette in row 22), DrawOTag our packet (draw area/offset re-set from libgpu's copy of the
             current DRAWENV $8007A2FC, a raw-texture sprite), LoadImage SAVE back. All four go through libgpu's GPU
             queue in that order, so the borrowed strip is the game's own again before its next frame is drawn.
"""
import csv
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paths
import smallfont
from mipsasm import assemble

MAGIC = 0x53584656            # "VFXS"
BASE, LIMIT = 0x801E1000, 0x801FD000
NAME = "\\SYSTEM\\SUBTITLE.BIN;1"
LOADHOOK, LOAD_ROOM = 0x80082674, 0x80082704 - 0x80082674
SUBDRAW, DRAW_ROOM = 0x800825BC, 0x80082614 - 0x800825BC
HOOK_LOAD, READFILE = 0x80019424, 0x8004D9A0
HOOK_DRAW, DRAWOTAG = 0x8001A824, 0x80057984
LOADIMAGE, STOREIMAGE = 0x8005763C, 0x8005769C
DRAWENV = 0x8007A2FC          # libgpu's copy of the last PutDrawEnv: clip x, y, w, h, offset x, y (halfwords)
NCLIP = 414
TVX, TVY = 256, 488           # borrowed VRAM strip (below both 320x240 display buffers), 64 x 23 halfwords
TW, TH = 256, 22
SX, SY = 32, 200              # on screen (320x240, from the clip corner)
WRAP = 246
HOLD = 45                     # sectors (0.3 s) a line stays after its end time, unless the next one starts
EXE_BASE = 0x80010800         # file offset -> address

STUB_LOAD = r"""
LOADHOOK:                   # a0 = file name, a1 = where (module loader); then the game's reader as before
    lui t0, %hi(BASE)
    lw t1, %lo(BASE)(t0)
    lui t2, MAGHI
    ori t2, t2, MAGLO
    beq t1, t2, LH_GO
    nop
    addiu sp, sp, -32
    sw ra, 16(sp)
    sw a0, 20(sp)
    sw a1, 24(sp)
    lui a0, %hi(SUBNAME)
    addiu a0, a0, %lo(SUBNAME)
    lui a1, %hi(BASE)
    jal READFILE
    addiu a1, a1, %lo(BASE)
    lw ra, 16(sp)
    lw a0, 20(sp)
    lw a1, 24(sp)
    addiu sp, sp, 32
LH_GO:
    j READFILE
    nop
SUBNAME:
    .byte NAMEBYTES
"""

STUB_DRAW = r"""
SUBDRAW:                    # a0 = the frame's list (replaces jal DrawOTag)
    lui t1, %hi(BASE)
    addiu t1, t1, %lo(BASE)
    lw t2, 0(t1)
    lui t3, MAGHI
    ori t3, t3, MAGLO
    bne t2, t3, SD_GO
    addiu t4, t1, 4
    jr t4                   # BASE + 4 (t1 = BASE, a0 = list)
    nop
SD_GO:
    j DRAWOTAG
    nop
"""

BLOCK = r"""
BLK:
    .word MAGIC
DRAW:                       # a0 = the frame's list, t1 = block
    addiu sp, sp, -40
    sw ra, 32(sp)
    sw s0, 28(sp)
    sw s1, 24(sp)
    jal DRAWOTAG            # the game's own list first, as before
    move s1, t1
    lui t0, 0x8008
    lw t1, 0x422c(t0)       # voice player state: 2 = playing
    addiu t2, zero, 2
    bne t1, t2, DR_END
    nop
    lw t3, 0x4260(t0)       # clip number
    lw t4, 0x427c(t0)       # sectors read since the clip's start
    sltiu t5, t3, NCLIP
    beq t5, zero, DR_END
    sll t3, t3, 2
    addu t3, t3, s1
    lw t5, %lo(CLIPS)(t3)   # its cue list {count, 0, then count x {start, end, text address}} (0 = none)
    nop
    beq t5, zero, DR_END
    nop
    lhu t6, 0(t5)
    addiu t5, t5, 4
DR_CUE:
    beq t6, zero, DR_END
    nop
    lhu t7, 0(t5)
    lhu t8, 2(t5)
    slt t9, t4, t7          # before its start?
    bne t9, zero, DR_NEXT
    slt t9, t4, t8          # before its end?
    bne t9, zero, DR_HIT
    nop
DR_NEXT:
    addiu t6, t6, -1
    b DR_CUE
    addiu t5, t5, 8
DR_HIT:
    lw s0, 4(t5)            # text
    lw t1, %lo(DRAWN)(s1)
    nop
    beq t1, s0, DR_HAVE
    nop
    sw s0, %lo(DRAWN)(s1)
    bal RENDER
    move a0, s0
DR_HAVE:                    # packet: area + offset as the current draw environment, texture page, box, sprite
    move t9, s0             # text (its box {x, y, width / 2, height} in the 4 bytes before it)
    lui t0, %hi(DRAWENV)
    lh t1, %lo(DRAWENV)(t0)
    lh t2, %lo(DRAWENV+2)(t0)
    lh t3, %lo(DRAWENV+4)(t0)
    lh t4, %lo(DRAWENV+6)(t0)
    lh t5, %lo(DRAWENV+8)(t0)
    lh t6, %lo(DRAWENV+10)(t0)
    addiu s0, s1, %lo(PKT)
    andi t7, t1, 0x3ff
    andi t8, t2, 0x3ff
    sll t8, t8, 10
    or t7, t7, t8
    lui t8, 0xe300
    or t7, t7, t8
    sw t7, 8(s0)            # E3 area top left
    addu t7, t1, t3
    addiu t7, t7, -1
    andi t7, t7, 0x3ff
    addu t8, t2, t4
    addiu t8, t8, -1
    andi t8, t8, 0x3ff
    sll t8, t8, 10
    or t7, t7, t8
    lui t8, 0xe400
    or t7, t7, t8
    sw t7, 12(s0)           # E4 area bottom right
    andi t7, t5, 0x7ff
    andi t8, t6, 0x7ff
    sll t8, t8, 11
    or t7, t7, t8
    lui t8, 0xe500
    or t7, t7, t8
    sw t7, 16(s0)           # E5 offset
    subu t7, t1, t5
    addiu t7, t7, SX        # picture x, y (relative to the drawing offset)
    subu t8, t2, t6
    addiu t8, t8, SY
    beq zero, zero, BX_YES  # BOX3D: always a box (flight: the HUD text is under the lines); `bne t1, t5, BX_NO` = no box on 3D screens
    nop
BX_YES:
    lbu a1, -4(t9)          # black box behind the text (the game's own text may be under it)
    lbu a2, -3(t9)
    addu a1, a1, t7
    addu a2, a2, t8
    andi a1, a1, 0xffff
    sll a2, a2, 16
    or a1, a1, a2
    lbu a2, -2(t9)
    lbu a3, -1(t9)
    sll a2, a2, 1
    sll a3, a3, 16
    or a2, a2, a3
    lui a3, 0x6000
    sw a3, 20(s0)
    sw a1, 24(s0)
    b BX_DONE
    sw a2, 28(s0)
BX_NO:
    sw zero, 20(s0)         # (three GPU no-ops)
    sw zero, 24(s0)
    sw zero, 28(s0)
BX_DONE:
    andi t7, t7, 0xffff
    sll t8, t8, 16
    or t7, t7, t8
    sw t7, 36(s0)           # sprite x, y
    addiu a0, s1, %lo(RECT)
    jal STOREIMAGE          # keep what the game has in the borrowed strip
    addiu a1, s1, %lo(SAVE)
    addiu a0, s1, %lo(RECT)
    jal LOADIMAGE
    addiu a1, s1, %lo(TBUF)
    jal DRAWOTAG
    addiu a0, s1, %lo(PKT)
    addiu a0, s1, %lo(RECT)
    jal LOADIMAGE           # and give it back
    addiu a1, s1, %lo(SAVE)
DR_END:
    lw ra, 32(sp)
    lw s0, 28(sp)
    lw s1, 24(sp)
    jr ra
    addiu sp, sp, 40

RENDER:                     # a0 = text {y, x, letters, [10, x, letters], 0} -> TBUF (1 black, 2 white); s1 = block
    addiu sp, sp, -40
    sw ra, 36(sp)
    sw s2, 8(sp)
    sw s3, 12(sp)
    sw s4, 16(sp)
    sw s5, 20(sp)
    sw s6, 24(sp)
    move s2, a0
    addiu t0, s1, %lo(TBUF)
    addiu t1, zero, TWORDS
BR_CLR:
    sw zero, 0(t0)
    addiu t1, t1, -1
    bne t1, zero, BR_CLR
    addiu t0, t0, 4
    lbu s4, 0(s2)           # y of the first line
    lbu s3, 1(s2)           # x
    addiu s2, s2, 2
BR_CH:
    lbu t0, 0(s2)
    addiu s2, s2, 1
    beq t0, zero, BR_RET
    addiu t1, t0, -10
    bne t1, zero, BR_GL
    nop
    lbu s3, 0(s2)           # next line: its x
    addiu s2, s2, 1
    b BR_CH
    addiu s4, s4, 10
BR_GL:
    addiu t0, t0, -32
    sltiu t1, t0, 95
    bne t1, zero, BR_G2
    nop
    move t0, zero
BR_G2:
    sll t1, t0, 3
    sll t0, t0, 1
    addu t0, t0, t1         # * 10 bytes a glyph
    addiu t1, s1, %lo(BFONT)
    addu s5, t0, t1
    move s6, zero           # row
BR_ROW:
    addu t0, s5, s6
    lbu t7, 0(t0)
    move t8, zero           # column
BR_COL:
    beq t7, zero, BR_ROWN
    andi t0, t7, 0x80
    beq t0, zero, BR_COLN
    nop
    addu a1, s3, t8
    sw t7, 28(sp)
    sw t8, 32(sp)
    bal INK
    addu a2, s4, s6
    lw t7, 28(sp)
    lw t8, 32(sp)
BR_COLN:
    sll t7, t7, 1
    andi t7, t7, 0xff
    b BR_COL
    addiu t8, t8, 1
BR_ROWN:
    addiu s6, s6, 1
    sltiu t0, s6, 9
    bne t0, zero, BR_ROW
    nop
    lbu t0, 9(s5)           # advance
    nop
    b BR_CH
    addu s3, s3, t0
BR_RET:
    lw ra, 36(sp)
    lw s2, 8(sp)
    lw s3, 12(sp)
    lw s4, 16(sp)
    lw s5, 20(sp)
    lw s6, 24(sp)
    jr ra
    addiu sp, sp, 40

INK:                        # a1 = x, a2 = y: white pixel, black outline around it
    addiu sp, sp, -24
    sw ra, 20(sp)
    bal PX
    addiu a3, zero, 2
    addiu a3, zero, 1
    addiu a1, a1, 1
    bal PX
    nop
    addiu a2, a2, 1
    bal PX
    nop
    addiu a1, a1, -1
    bal PX
    nop
    addiu a2, a2, -2
    bal PX
    nop
    addiu a1, a1, -1
    bal PX
    addiu a2, a2, 1
    lw ra, 20(sp)
    addiu a1, a1, 1         # (back to the pixel)
    jr ra
    addiu sp, sp, 24

PX:                         # TBUF pixel (a1, a2) = a3; a3 = 1 (outline) only where still empty
    sltiu t0, a1, TW
    beq t0, zero, PX_R
    sltiu t0, a2, TH
    beq t0, zero, PX_R
    sll t0, a2, 7
    srl t1, a1, 1
    addu t0, t0, t1
    addu t0, t0, s1
    lbu t2, %lo(TBUF)(t0)
    andi t3, a1, 1
    sll t3, t3, 2
    srlv t4, t2, t3
    andi t4, t4, 15
    addiu t5, zero, 2
    beq a3, t5, PX_W
    nop
    bne t4, zero, PX_R
    nop
PX_W:
    addiu t6, zero, 15
    sllv t6, t6, t3
    nor t6, t6, zero
    and t2, t2, t6
    sllv t7, a3, t3
    or t2, t2, t7
    sb t2, %lo(TBUF)(t0)
PX_R:
    jr ra
    nop

    .align 2
DRAWN:
    .word 0
RECT:
    .half TVX, TVY, 64, 23
PKT:
    .word 0x0bffffff        # one packet, 11 words, end of list
    .word TPAGE             # E1 draw mode: texture page of the strip, 4-bit
    .word 0, 0, 0           # E3, E4, E5 (filled in)
    .word 0, 0, 0           # black box (or no-ops; filled in)
    .word 0x65808080        # sprite, raw texture
    .word 0                 # x, y (filled in)
    .half TUV, TCLUT        # u = 0, v = strip row in its texture page; palette
    .half TW, TH            # size
TBUF:
    .space TBYTES
PAL:
    .half 0, 0x8000, 0x7fff, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0
    .space 96
SAVE:
    .space 2944
BFONT:
    .byte FONTBYTES
    .align 2
CLIPS:
"""


def consts():
    v0 = TVY - 256
    return dict(TVX=TVX, TVY=TVY, MAGHI=MAGIC >> 16, MAGLO=MAGIC & 0xFFFF, MAGIC=MAGIC, BASE=BASE, READFILE=READFILE,
                DRAWOTAG=DRAWOTAG, LOADIMAGE=LOADIMAGE, STOREIMAGE=STOREIMAGE, DRAWENV=DRAWENV, NCLIP=NCLIP,
                TW=TW, TH=TH, TWORDS=TW * TH // 8, TBYTES=TW * TH // 2, SX=SX, SY=SY,
                TPAGE=0xE1000000 | (TVX // 64) | ((TVY // 256) << 4) | (1 << 10),
                TCLUT=((TVY + TH) << 6) | (TVX >> 4), TUV=(TVY - 256) << 8)


def subst(src, c):
    import re
    for k in sorted(c, key=len, reverse=True):
        src = re.sub(r"\b%s\b" % k, str(c[k]), src)
    return src


def cues():
    """{clip: [(start s, end s, English)]} from script/en/voices.tsv ('-' or empty = no subtitle)."""
    out = {}
    with open(os.path.join(paths.ROOT, "script", "en", "voices.tsv"), encoding="utf8") as f:
        for r in csv.DictReader((l for l in f if not l.startswith("#")), delimiter="\t"):
            t = r["english"].strip()
            if t and t != "-":
                out.setdefault(int(r["clip"]), []).append((float(r["start"]), float(r["end"]), t))
    for v in out.values():
        v.sort()
    return out


def encode(text):
    lines = smallfont.wrap(text, WRAP)
    if len(lines) > 2:
        raise ValueError("subtitle longer than 2 lines: %r" % text)
    out = [1 if len(lines) == 2 else 11]
    for i, ln in enumerate(lines):
        if i:
            out.append(10)
        out.append(max(1, (TW - smallfont.width(ln)) // 2))
        out += [ord(ch) for ch in ln]
    return bytes(out + [0])


def boxed(text):
    """{x, y, width / 2, height} of the black box behind the text (picture coordinates), then the text."""
    lines = smallfont.wrap(text, WRAP)
    x = max(0, min((TW - smallfont.width(ln)) // 2 for ln in lines) - 3)
    y, h = (0, TH) if len(lines) == 2 else (TH - 12, 12)
    return bytes([x, y, (TW - 2 * x) // 2, h]) + encode(text)


def block():
    """SUBTITLE.BIN: code (assembled for the block's own base register) + clip table + cue lists + texts."""
    c = consts()
    c["FONTBYTES"] = ", ".join(str(b) for b in smallfont.data())
    code, sym = assemble(subst(BLOCK, c), 0x80000000, extern={"DRAWOTAG": DRAWOTAG, "LOADIMAGE": LOADIMAGE,
                                                                "STOREIMAGE": STOREIMAGE})
    assert sym["CLIPS"] - 0x80000000 == len(code) and len(code) < 0x8000
    cl = cues()
    tab = bytearray(4 * NCLIP)
    lists, texts = bytearray(), bytearray()
    pos_lists = len(code) + len(tab)
    pending = []
    for n in range(NCLIP):
        if n not in cl:
            continue
        struct.pack_into("<I", tab, 4 * n, BASE + pos_lists + len(lists))
        cs = cl[n]
        lists += struct.pack("<HH", len(cs), 0)
        for k, (a, b, t) in enumerate(cs):
            s0 = max(0, round(a * 150))
            e0 = round(b * 150) + HOLD
            if k + 1 < len(cs):
                e0 = min(e0, max(round(cs[k + 1][0] * 150), round(b * 150)))
            pending.append((len(lists) + 4, t))
            lists += struct.pack("<HHI", s0, e0, 0)
    pos_texts = pos_lists + len(lists)
    seen = {}
    for at, t in pending:
        if t not in seen:
            seen[t] = BASE + pos_texts + len(texts) + 4
            texts += boxed(t)
        struct.pack_into("<I", lists, at, seen[t])
    out = code + bytes(tab) + bytes(lists) + bytes(texts)
    out += bytes((-len(out)) % 2048)
    assert BASE + len(out) <= LIMIT, (hex(BASE + len(out)), "past the free RAM")
    return out


def patch_exe(exe):
    exe = bytearray(exe)
    c = consts()
    c["NAMEBYTES"] = ", ".join(str(b) for b in NAME.encode("ascii") + b"\0")
    off = lambda a: a - EXE_BASE
    for src, at, room in ((STUB_LOAD, LOADHOOK, LOAD_ROOM), (STUB_DRAW, SUBDRAW, DRAW_ROOM)):
        code, _ = assemble(subst(src, c), at, extern={"READFILE": READFILE, "DRAWOTAG": DRAWOTAG})
        assert len(code) <= room, (hex(at), len(code), room)
        exe[off(at):off(at) + len(code)] = code
    jal = lambda t: 0x0C000000 | (t >> 2) & 0x3FFFFFF
    for at, old, new in ((HOOK_LOAD, READFILE, LOADHOOK), (HOOK_DRAW, DRAWOTAG, SUBDRAW)):
        assert struct.unpack_from("<I", exe, off(at))[0] == jal(old), hex(at)
        struct.pack_into("<I", exe, off(at), jal(new))
    return bytes(exe)


def files(exe=None, log=print):
    exe = exe or open(os.path.join(paths.DISCDIR, "SLPS_022.37"), "rb").read()
    blk = block()
    log(f"voice subtitles: SUBTITLE.BIN {len(blk)} bytes, ${BASE:08X}-${BASE + len(blk):08X}")
    return {"/SYSTEM/SUBTITLE.BIN": blk, "/SLPS_022.37": patch_exe(exe)}


if __name__ == "__main__":
    files()
