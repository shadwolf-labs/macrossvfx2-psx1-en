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
TVX, TVY = 320, 478           # borrowed VRAM strip (beside the 320x240 display buffers), 64 x 33 halfwords
TW, TH = 256, 32              # picture: 3 lines of the small font with outline
SX, SY = 32, 190              # on screen (320x240, from the clip corner): bottom line ends at line 222
WRAP, WRAPN = 246, 160       # line width: 2D screens / 3D screens (flight: between the HUD columns x 80..240)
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
    lw s0, 4(t5)            # text (plain ASCII, 0-terminated)
    lui t0, %hi(DRAWENV)
    lh t1, %lo(DRAWENV)(t0)
    lh t5, %lo(DRAWENV+8)(t0)
    nop
    xor t2, t1, t5
    sltu t2, zero, t2       # 1 = 3D screen (offset not at the clip corner: flight, fighter select): narrow lines
    lw t3, %lo(DRAWN)(s1)
    lw t4, %lo(DMODE)(s1)
    nop
    bne t3, s0, DR_NEW
    nop
    beq t4, t2, DR_HAVE
    nop
DR_NEW:
    sw zero, %lo(MDRAWN)(s1)    # (the movie picture is gone from TBUF)
    sw s0, %lo(DRAWN)(s1)
    sw t2, %lo(DMODE)(s1)
    addiu a1, zero, WRAPW
    beq t2, zero, DR_R
    nop
    addiu a1, zero, WRAPN
DR_R:
    bal RENDER
    move a0, s0
DR_HAVE:                    # packet: area + offset as the current draw environment, texture page, box, sprite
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
    lw a1, %lo(BOXX)(s1)    # black box behind the lines (the game's own text may be under them)
    lw a2, %lo(BOXY)(s1)
    nop
    addu a1, a1, t7
    addu a2, a2, t8
    andi a1, a1, 0xffff
    sll a2, a2, 16
    or a1, a1, a2
    lw a2, %lo(BOXW)(s1)
    lw a3, %lo(BOXH)(s1)
    nop
    sll a3, a3, 16
    or a2, a2, a3
    lui a3, 0x6000
    sw a3, 20(s0)
    sw a1, 24(s0)
    sw a2, 28(s0)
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

MOVHOOK:                    # movie player, after a frame's picture strips are queued (replaces `lw v0, 8(s6)`):
    addiu sp, sp, -40       # s6 = player struct (+0x1c last frame); returns v0 = 8(s6) as the replaced load
    sw ra, 32(sp)
    sw s0, 28(sp)
    sw s1, 24(sp)
    lui s1, BASEHI
    addiu s1, s1, BASELO
    lw t0, 0x1c(s6)         # which movie: by its last frame number
    addiu t1, s1, %lo(MOVTAB)
MV_TAB:
    lw t2, 0(t1)
    lw t5, 4(t1)
    beq t2, zero, MV_END
    nop
    beq t2, t0, MV_LIST
    nop
    b MV_TAB
    addiu t1, t1, 8
MV_LIST:
    beq t5, zero, MV_END
    lui t1, 0x800c
    lw t4, -0x6180(t1)      # frame number (from the frame's own sector header)
    lhu t6, 0(t5)
    addiu t5, t5, 4
MV_CUE:
    beq t6, zero, MV_END
    nop
    lhu t7, 0(t5)
    lhu t8, 2(t5)
    slt t9, t4, t7
    bne t9, zero, MV_NEXT
    slt t9, t4, t8
    bne t9, zero, MV_HIT
    nop
MV_NEXT:
    addiu t6, t6, -1
    b MV_CUE
    addiu t5, t5, 8
MV_HIT:
    lw s0, 4(t5)
    lw t0, %lo(MDRAWN)(s1)
    nop
    beq t0, s0, MV_UP
    nop
    sw s0, %lo(MDRAWN)(s1)
    sw zero, %lo(DRAWN)(s1)     # (the voice picture is gone from TBUF)
    move a0, s0
    bal RENDER
    addiu a1, zero, WRAPW
    bal CONV24
    nop
MV_UP:
    lui t0, 0x800c
    lhu t1, -0x6188(t0)     # this frame's place in video memory: x (halfwords), y
    lhu t2, -0x6186(t0)
    lw t3, %lo(MX)(s1)
    lw t4, %lo(MY)(s1)
    addu t1, t1, t3
    addu t2, t2, t4
    sh t1, %lo(MRECT)(s1)
    sh t2, %lo(MRECT+2)(s1)
    addiu a0, s1, %lo(MRECT)
    jal LOADIMAGE           # queued after the picture strips: lands on top of this frame
    addiu a1, s1, %lo(MBUF)
MV_END:
    lw v0, 8(s6)
    lw ra, 32(sp)
    lw s0, 28(sp)
    lw s1, 24(sp)
    jr ra
    addiu sp, sp, 40

CONV24:                     # box of TBUF (x from BOXX rounded down to even, rows BOXY..TH-1) -> MBUF 24-bit, MRECT size
    lw t0, %lo(BOXX)(s1)
    lw t1, %lo(BOXY)(s1)
    addiu t9, zero, -2
    and t0, t0, t9          # even x: whole 24-bit pixels in halfwords
    addiu t2, zero, TW
    sll t3, t0, 1
    subu t2, t2, t3         # width (multiple of 4)
    addiu t3, zero, TH
    subu t3, t3, t1         # rows
    addiu t4, t0, SX
    srl t5, t4, 1
    addu t4, t4, t5         # screen x * 3 / 2
    sw t4, %lo(MX)(s1)
    addiu t4, t1, SY
    sw t4, %lo(MY)(s1)
    srl t5, t2, 1
    addu t5, t5, t2         # width * 3 / 2 halfwords
    sh t5, %lo(MRECT+4)(s1)
    sh t3, %lo(MRECT+6)(s1)
    addiu t6, s1, %lo(MBUF)
CV_ROW:
    beq t3, zero, CV_R
    sll t7, t1, 7           # TBUF row
    addu t7, t7, s1
    move t8, zero           # column
CV_COL:
    addu t9, t0, t8         # TBUF x
    srl a0, t9, 1
    addu a0, a0, t7
    lbu a1, %lo(TBUF)(a0)
    andi a2, t9, 1
    sll a2, a2, 2
    srlv a1, a1, a2
    andi a1, a1, 15
    addiu a2, zero, 2
    bne a1, a2, CV_BL
    move a3, zero
    addiu a3, zero, 0xf0
CV_BL:
    sb a3, 0(t6)
    sb a3, 1(t6)
    sb a3, 2(t6)
    addiu t6, t6, 3
    addiu t8, t8, 1
    bne t8, t2, CV_COL
    nop
    addiu t1, t1, 1
    b CV_ROW
    addiu t3, t3, -1
CV_R:
    jr ra
    nop

RENDER:                     # a0 = text, a1 = wrap width -> lines laid out (as smallfont.wrap), drawn centred at the
    addiu sp, sp, -48       # bottom of TBUF (1 black outline, 2 white), box BOXX/Y/W/H around them; s1 = block
    sw ra, 44(sp)
    sw s0, 8(sp)
    sw s2, 12(sp)
    sw s3, 16(sp)
    sw s4, 20(sp)
    sw s5, 24(sp)
    sw s6, 28(sp)
    sw s7, 32(sp)
    move s2, a0
    move s7, a1
    addiu t0, s1, %lo(TBUF)
    addiu t1, zero, TWORDS
BR_CLR:
    sw zero, 0(t0)
    addiu t1, t1, -1
    bne t1, zero, BR_CLR
    addiu t0, t0, 4
    sw zero, %lo(NL)(s1)
    move s3, s2             # line start
    move s4, zero           # advances since the line start
    move s5, zero           # last space (0 = none yet)
    move s6, zero           # advances before it
LY_CH:
    lbu t0, 0(s2)
    nop
    beq t0, zero, LY_END
    addiu t1, t0, -32
    bne t1, zero, LY_NS
    nop
    move s5, s2
    move s6, s4
LY_NS:
    sltiu t2, t1, 95
    bne t2, zero, LY_G
    nop
    move t1, zero
LY_G:
    sll t2, t1, 3
    sll t1, t1, 1
    addu t1, t1, t2
    addu t1, t1, s1
    lbu t2, %lo(BFONT+9)(t1)
    nop
    addu s4, s4, t2
    addiu t3, s4, -GAP
    slt t3, s7, t3          # wider than the wrap width?
    beq t3, zero, LY_NX
    addiu t4, t0, -32
    beq t4, zero, LY_NX     # (a space never breaks)
    nop
    beq s5, zero, LY_NX     # (no space yet)
    nop
    move a0, s3             # line = start .. last space
    subu a1, s5, s3
    bal EMIT
    addiu a2, s6, -GAP
    addiu s3, s5, 1
    subu s4, s4, s6
    lbu t2, %lo(BFONT+9)(s1)   # space advance
    nop
    subu s4, s4, t2
    move s5, zero
LY_NX:
    b LY_CH
    addiu s2, s2, 1
LY_END:
    move a0, s3
    subu a1, s2, s3
    bal EMIT
    addiu a2, s4, -GAP
    lw t0, %lo(NL)(s1)      # lines at the bottom: first line y = 1 + 10 * (3 - lines)
    nop
    addiu t1, zero, 3
    subu t1, t1, t0
    sll t2, t1, 3
    sll t1, t1, 1
    addu t1, t1, t2
    addiu s4, t1, 1
    addiu t2, s4, -1
    sw t2, %lo(BOXY)(s1)
    addiu t3, zero, TH
    subu t3, t3, t2
    sw t3, %lo(BOXH)(s1)
    addiu t9, zero, TW
    sw t9, %lo(BOXX)(s1)
    move s7, zero           # line number
DL_LINE:
    lw t0, %lo(NL)(s1)
    nop
    slt t1, s7, t0
    beq t1, zero, DL_DONE
    sll t1, s7, 2
    sll t2, s7, 3
    addu t1, t1, t2
    addu t1, t1, s1
    lw s2, %lo(LN)(t1)
    lw s0, %lo(LN+4)(t1)
    lw t3, %lo(LN+8)(t1)
    addiu t4, zero, TW
    subu t4, t4, t3
    sra s3, t4, 1           # x: centred
    lw t5, %lo(BOXX)(s1)
    nop
    slt t6, s3, t5
    beq t6, zero, DL_C
    nop
    sw s3, %lo(BOXX)(s1)
DL_C:
    beq s0, zero, DL_NEXT
    nop
    lbu t0, 0(s2)
    addiu s2, s2, 1
    addiu s0, s0, -1
    addiu t0, t0, -32
    sltiu t1, t0, 95
    bne t1, zero, DG_2
    nop
    move t0, zero
DG_2:
    sll t1, t0, 3
    sll t0, t0, 1
    addu t0, t0, t1         # * 10 bytes a glyph
    addiu t1, s1, %lo(BFONT)
    addu s5, t0, t1
    move s6, zero           # row
DG_ROW:
    addu t0, s5, s6
    lbu t7, 0(t0)
    move t8, zero           # column
DG_COL:
    beq t7, zero, DG_ROWN
    andi t0, t7, 0x80
    beq t0, zero, DG_COLN
    nop
    addu a1, s3, t8
    sw t7, 36(sp)
    sw t8, 40(sp)
    bal INK
    addu a2, s4, s6
    lw t7, 36(sp)
    lw t8, 40(sp)
DG_COLN:
    sll t7, t7, 1
    andi t7, t7, 0xff
    b DG_COL
    addiu t8, t8, 1
DG_ROWN:
    addiu s6, s6, 1
    sltiu t0, s6, 9
    bne t0, zero, DG_ROW
    nop
    lbu t0, 9(s5)           # advance
    nop
    b DL_C
    addu s3, s3, t0
DL_NEXT:
    addiu s7, s7, 1
    b DL_LINE
    addiu s4, s4, 10
DL_DONE:
    lw t0, %lo(BOXX)(s1)    # box: 3 px left of the widest line, symmetric
    nop
    addiu t0, t0, -3
    bgez t0, DB_1
    nop
    move t0, zero
DB_1:
    sw t0, %lo(BOXX)(s1)
    addiu t1, zero, TW
    sll t2, t0, 1
    subu t1, t1, t2
    sw t1, %lo(BOXW)(s1)
    lw ra, 44(sp)
    lw s0, 8(sp)
    lw s2, 12(sp)
    lw s3, 16(sp)
    lw s4, 20(sp)
    lw s5, 24(sp)
    lw s6, 28(sp)
    lw s7, 32(sp)
    jr ra
    addiu sp, sp, 48

EMIT:                       # line a0 = start, a1 = length, a2 = width -> LN[NL++] (at most 3)
    lw t5, %lo(NL)(s1)
    nop
    sltiu t6, t5, 3
    beq t6, zero, EM_R
    sll t6, t5, 2
    sll t7, t5, 3
    addu t6, t6, t7
    addu t6, t6, s1
    sw a0, %lo(LN)(t6)
    sw a1, %lo(LN+4)(t6)
    sw a2, %lo(LN+8)(t6)
    addiu t5, t5, 1
    sw t5, %lo(NL)(s1)
EM_R:
    jr ra
    nop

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
MDRAWN:
    .word 0
MX:
    .word 0
MY:
    .word 0
MRECT:
    .half 0, 0, 0, 0
MOVTAB:                     # {last frame of the movie, its cue list} (filled in by tools/voicesubs.py)
    .word 0, 0, 0, 0, 0, 0
DMODE:
    .word 0
NL:
    .word 0
LN:
    .word 0, 0, 0, 0, 0, 0, 0, 0, 0
BOXX:
    .word 0
BOXY:
    .word 0
BOXW:
    .word 0
BOXH:
    .word 0
RECT:
    .half TVX, TVY, 64, TH1
PKT:
    .word 0x0bffffff        # one packet, 11 words, end of list
    .word TPAGE             # E1 draw mode: texture page of the strip, 4-bit
    .word 0, 0, 0           # E3, E4, E5 (filled in)
    .word 0x60000000, 0, 0  # black box (filled in)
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
    .space SAVEB
MBUF:
    .space MBYTES
BFONT:
    .byte FONTBYTES
    .align 2
CLIPS:
"""


def consts():
    v0 = TVY - 256
    return dict(TVX=TVX, TVY=TVY, MAGHI=MAGIC >> 16, MAGLO=MAGIC & 0xFFFF, MAGIC=MAGIC, BASE=BASE, READFILE=READFILE,
                DRAWOTAG=DRAWOTAG, LOADIMAGE=LOADIMAGE, STOREIMAGE=STOREIMAGE, DRAWENV=DRAWENV, NCLIP=NCLIP,
                TW=TW, TH=TH, TH1=TH + 1, BASEHI=(BASE + 0x8000) >> 16, BASELO=BASE & 0xFFFF, MBYTES=TW * 22 * 3, SAVEB=64 * (TH + 1) * 2, WRAPW=WRAP, WRAPN=WRAPN, GAP=smallfont.GAP, TWORDS=TW * TH // 8, TBYTES=TW * TH // 2, SX=SX, SY=SY,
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


MOVIES = {"OP": 0x858, "INTMISON": 0x53C}      # movie -> its last frame (the player's +0x1c, MODULE00 calls)
MOV_FILE, MOV_HOOK, MOV_OLD = "/DATA00/MODULE00.BIN", 0x8009FCBC, 0x8EC20008   # lw v0,8(s6) after a frame's strips
MOD_BASE = 0x80090158
FPS = 15


def movie_cues():
    """{movie: [(start s, end s, English)]} from script/en/movies.tsv (seconds from the movie's start)."""
    out = {}
    with open(os.path.join(paths.ROOT, "script", "en", "movies.tsv"), encoding="utf8") as f:
        for r in csv.DictReader((l for l in f if not l.startswith("#")), delimiter="\t"):
            t = r["english"].strip()
            if t and t != "-":
                out.setdefault(r["movie"], []).append((float(r["start"]), float(r["end"]), t))
    for v in out.values():
        v.sort()
    return out


def check(text):
    """The game lays the lines out itself (RENDER, same rule as smallfont.wrap): at most 3 lines either way."""
    if not text.isascii() or "\n" in text:
        raise ValueError("subtitle text must be plain ASCII on one line: %r" % text)
    for w in (WRAP, WRAPN):
        if len(smallfont.wrap(text, w)) > 3:
            raise ValueError("subtitle longer than 3 lines at width %d: %r" % (w, text))
    return text.encode("ascii") + b"\0"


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
    mtab = []
    for m, last in MOVIES.items():
        cs = movie_cues().get(m, [])
        mtab.append((last, BASE + pos_lists + len(lists) if cs else 0))
        if cs:
            lists += struct.pack("<HH", len(cs), 0)
            for a, b, t in cs:
                if len(smallfont.wrap(t, WRAP)) > 2:
                    raise ValueError("movie subtitle longer than 2 lines: %r" % t)
                pending.append((len(lists) + 4, t))
                lists += struct.pack("<HHI", round(a * FPS), round(b * FPS), 0)
    code = bytearray(code)
    for k, (last, at) in enumerate(mtab):
        struct.pack_into("<II", code, sym["MOVTAB"] - 0x80000000 + 8 * k, last, at)
    code = bytes(code)
    pos_texts = pos_lists + len(lists)
    seen = {}
    for at, t in pending:
        if t not in seen:
            seen[t] = BASE + pos_texts + len(texts)
            texts += check(t)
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


def patch_module(mod):
    """MODULE00: the movie player's per-frame load -> jal MOVHOOK (in SUBTITLE.BIN, loaded before any module)."""
    c = consts()
    c["FONTBYTES"] = "0"
    _, sym = assemble(subst(BLOCK, c), 0x80000000, extern={"DRAWOTAG": DRAWOTAG, "LOADIMAGE": LOADIMAGE,
                                                             "STOREIMAGE": STOREIMAGE})
    mod = bytearray(mod)
    at = MOV_HOOK - MOD_BASE
    assert struct.unpack_from("<I", mod, at)[0] == MOV_OLD
    struct.pack_into("<I", mod, at, 0x0C000000 | ((BASE + sym["MOVHOOK"] - 0x80000000) >> 2) & 0x3FFFFFF)
    return bytes(mod)


def files(exe=None, log=print):
    exe = exe or open(os.path.join(paths.DISCDIR, "SLPS_022.37"), "rb").read()
    mod = open(os.path.join(paths.DISCDIR, "DATA00", "MODULE00.BIN"), "rb").read()
    blk = block()
    log(f"voice subtitles: SUBTITLE.BIN {len(blk)} bytes, ${BASE:08X}-${BASE + len(blk):08X}")
    return {"/SYSTEM/SUBTITLE.BIN": blk, "/SLPS_022.37": patch_exe(exe), MOV_FILE: patch_module(mod)}


if __name__ == "__main__":
    files()
