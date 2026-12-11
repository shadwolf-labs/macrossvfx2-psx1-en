"""Check RAM dumps (Redux *.ram, 2 MB) for the subtitle block: unchanged (apart from its work areas) and the stack
never reaching it. python -X utf8 tools/memcheck.py DUMP.ram ...   (compares with the SUBTITLE.BIN of tools/voicesubs)"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import voicesubs
from mipsasm import assemble

blk = voicesubs.block()
c = voicesubs.consts()
c["FONTBYTES"] = "0"
_, sym = assemble(voicesubs.subst(voicesubs.BLOCK, c), 0x80000000)
work = (sym["DRAWN"] - 0x80000000, sym["BFONT"] - 0x80000000)      # variables, packet, picture, save buffers
B = voicesubs.BASE - 0x80000000
for p in sys.argv[1:]:
    r = open(p, "rb").read()
    mine = r[B:B + len(blk)]
    diff = [i for i in range(len(blk)) if mine[i] != blk[i] and not work[0] <= i < work[1]]
    end = B + len(blk)
    low = next((a for a in range(end, 0x1FFFF0) if r[a]), None)      # lowest non-zero byte above the block = stack
    print(os.path.basename(p), "block", "OK" if not diff else "CHANGED at %d places (first $%08X)" % (len(diff), 0x801E1000 + diff[0]),
          "| deepest stack $%08X" % (0x80000000 + low) if low else "", "| room $%X" % (low - end) if low else "")
