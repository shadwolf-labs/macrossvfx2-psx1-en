"""Write script/VFX2_script.xlsx (not in git: holds the game's Japanese text).
  python -X utf8 tools/export_script.py          (needs openpyxl)

Sheets:
- Voices: every voice clip (VOICE.XA, tools/voiceclips.py) cut into subtitle cues: clip, channel, where it plays
  (as far as known), start/end (s from the clip start), Japanese (checked Whisper draft, work/voices_ja.tsv),
  English (script/en/voices.tsv, the text that goes into the game), note ("?" = check by ear).
- Pictures: English text drawn into the game's pictures (briefing pages, plane descriptions, memory card and
  calibration messages, Personal Data joke), from script/en/*.txt/.tsv. The Japanese is only in the pictures.
- Notes: how to read the sheet.
"""
import csv
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paths
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill

OUT = os.path.join(paths.ROOT, "script", "VFX2_script.xlsx")

# where clips play, as far as known (NOTES.md "Voices"); clip number -> text
WHERE = {}
for n in range(0, 4): WHERE[n] = "story scene 1 (narration)"
for n in range(4, 22): WHERE[n] = "missions: operator warnings (any mission)"
for n in range(22, 26): WHERE[n] = "story scene 1"
for n in range(40, 47): WHERE[n] = "mission 1 briefing"
STAGE_CLIPS = {"stage 01 (mission 1)": [26, 27, 29, 30, 32, 33, 34, 36, 37, 38, 39],
               "stage 02": list(range(49, 61)), "stage 04": [95, 97, 104, 105],
               "stage 07": [186, 187, 188, 192, 193, 194, 199, 200],
               "stage 08": [219, 227, 228, 232, 233, 234, 235, 236],
               "stage 11": [320, 323, 324, 325, 332, 333, 334],
               "stage 12": [346, 352, 353, 354, 355, 360], "stage 14": [384, 387, 388, 389, 394, 395],
               "stage 15": [404, 407, 408]}
for st, ns in STAGE_CLIPS.items():
    for n in ns:
        WHERE.setdefault(n, st + " (in flight)")


def sheet(wb, title, head, widths):
    ws = wb.create_sheet(title)
    ws.append(head)
    for c in ws[1]:
        c.font = Font(bold=True)
        c.fill = PatternFill("solid", fgColor="DDDDDD")
    for i, w in enumerate(widths):
        ws.column_dimensions[chr(65 + i)].width = w
    ws.freeze_panes = "A2"
    return ws


def main():
    clips = {int(r["index"]): r for r in csv.DictReader(open(os.path.join(paths.ROOT, "work", "voice_clips.tsv")),
                                                          delimiter="\t")}
    ja = list(csv.DictReader(open(os.path.join(paths.ROOT, "work", "voices_ja.tsv"), encoding="utf8"),
                             delimiter="\t"))
    en = list(csv.DictReader(open(os.path.join(paths.ROOT, "script", "en", "voices.tsv"), encoding="utf8"),
                             delimiter="\t"))
    assert len(ja) == len(en)
    wb = Workbook()
    wb.remove(wb.active)
    ws = sheet(wb, "Voices", ["Clip", "Channel", "Where", "Start", "End", "Japanese", "English", "Note"],
               [6, 8, 30, 7, 7, 60, 60, 30])
    wrap = Alignment(wrap_text=True, vertical="top")
    flag = PatternFill("solid", fgColor="FFF2CC")
    for j, e in zip(ja, en):
        n = int(e["clip"])
        ws.append([n, int(clips[n]["channel"]), WHERE.get(n, ""), float(e["start"]), float(e["end"]),
                   j["japanese"], e["english"], j["note"]])
        for c in ws[ws.max_row]:
            c.alignment = wrap
        if j["note"].startswith("?"):
            for c in ws[ws.max_row]:
                c.fill = flag
    mv = sheet(wb, "Movies", ["Movie", "Start", "End", "Japanese", "English"], [10, 7, 7, 60, 60])
    for r in csv.DictReader((l for l in open(os.path.join(paths.ROOT, "work", "movies_ja.tsv"), encoding="utf8")
                             if not l.startswith("#")), delimiter="\t"):
        mv.append([r["movie"], float(r["start"]), float(r["end"]), r["japanese"], r["english"]])
        for c in mv[mv.max_row]:
            c.alignment = wrap
            if "(?)" in r["japanese"]:
                c.fill = flag
    pics = sheet(wb, "Pictures", ["Screen", "File", "Picture", "English"], [22, 26, 12, 100])
    import brfpics, linepics, personalpic, planepics
    for pg in brfpics.pages():
        txt = "\n".join(l[2:] if l[:2] in ("# ", "~ ") else l for l in pg["lines"]
                        if not l.startswith(("keep ", "at ")))
        pics.append(["Mission briefing", f"DATA00/BRF/{pg['file']}.TIX", f"block {pg['block']}", txt])
    for b, t in sorted(planepics.texts().items()):
        pics.append(["Fighter select", "DATA00/IMAGE020.TIX", f"block {b}", t])
    for (f, b), rows in sorted(linepics.entries().items()):
        what = "Controller calibration" if "ADJUST" in f else "Memory card"
        for r, t in sorted(rows.items()):
            pics.append([what, f, f"block {b} row {r}", t])
    for e in personalpic.entries():
        pics.append(["Personal Data (joke)", "DATA00/DEMO/DEMO00_2.TIX", "picture 0", e[0] + "  " + " ".join(e[1:])])
    for row in pics.iter_rows(min_row=2):
        for c in row:
            c.alignment = wrap
    notes = sheet(wb, "Notes", ["About this sheet"], [120])
    for t in ["Voices: one row per subtitle. Times are seconds from the start of the clip.",
              "Japanese = speech recognition (3 Whisper models) corrected by reading; not yet checked by ear.",
              "Yellow rows (Note starting with ?) = unsure what is said (settled by re-hearing with 6 speech models: tools/rehear.py).",
              "English = the text that will appear in the game (script/en/voices.tsv). Names: docs/glossary.md.",
              "Movies: OP.STR (opening) and INTMISON.STR; times are seconds from the movie start (script/en/movies.tsv).",
              "Title screen: 'Translation by shadwolf-labs' drawn into the title background (tools/titlepic.py).",
              "Pictures: English drawn into pictures; edit script/en/briefings.txt, planes.tsv, lines.tsv, personal.txt."]:
        notes.append([t])
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    wb.save(OUT)
    print(OUT, len(en), "voice rows")


if __name__ == "__main__":
    main()
