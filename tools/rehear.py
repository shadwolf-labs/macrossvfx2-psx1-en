"""Re-hear the unsure lines with more speech models (as Gatchaman PS2 did).
  python -X utf8 -I tools/rehear.py cut      cut each unsure line (+1 s each side, 16 kHz mono) to work/asr/rehear/wav
  python -X utf8 -I tools/rehear.py whisper  faster-whisper large-v2, large-v3, large-v3-turbo, medium on those cuts
  python -X utf8 -I tools/rehear.py table    one table: every model's text per line -> work/asr/rehear/all.tsv
Unsure = note starting with "?" in work/voices_ja.tsv, "(?)" in work/movies_ja.tsv.
The Hugging Face models (anime-whisper, kotoba-whisper) run from tools/asr_hf.py in work/asr/venv.
"""
import csv
import glob
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paths
import asr

R = os.path.join(paths.ROOT, "work", "asr", "rehear")
WAV = os.path.join(R, "wav")
MODELS = ["large-v2", "large-v3", "large-v3-turbo", "medium"]
HF = ["anime-whisper", "kotoba-whisper-v2.0"]
PAD = 1.0


def rows(f):
    with open(f, encoding="utf-8") as h:
        return list(csv.DictReader((l for l in h if not l.startswith("#")), delimiter="\t"))


def unsure():
    """[(id, source wav, start, end, japanese, english, note)]"""
    ch = {r["index"]: int(r["channel"]) for r in rows(os.path.join(paths.ROOT, "work", "voice_clips.tsv"))}
    out = []
    for r in rows(os.path.join(paths.ROOT, "work", "voices_ja.tsv")):
        if r["note"].startswith("?"):
            c = int(r["clip"])
            src = os.path.join(paths.ROOT, "work", "audio", "clips", "v%03d_c%02d.wav" % (c, ch[r["clip"]]))
            i = "v%03d_%05.1f" % (c, float(r["start"]))
            out.append((i, src, float(r["start"]), float(r["end"]), r["japanese"], r["english"], r["note"]))
    with open(os.path.join(paths.ROOT, "work", "movies_ja.tsv"), encoding="utf-8") as h:
        for l in h:
            p = l.rstrip("\n").split("\t")
            if l.startswith("#") or len(p) < 5 or "(?)" not in p[3]:
                continue
            src = os.path.join(paths.ROOT, "work", "audio", "movies", p[0] + ".wav")
            out.append(("%s_%05.1f" % (p[0], float(p[1])), src, float(p[1]), float(p[2]), p[3], p[4], "(?)"))
    return out


def cut():
    os.makedirs(WAV, exist_ok=True)
    for i, src, s, e, *_ in unsure():
        a = max(0.0, s - PAD)
        subprocess.run([paths.FFMPEG, "-v", "error", "-y", "-ss", "%.2f" % a, "-t", "%.2f" % (e + PAD - a), "-i", src,
                        "-ac", "1", "-ar", "16000", os.path.join(WAV, i + ".wav")], check=True)
    print(len(unsure()), "cuts")


def srt_text(f):
    if not os.path.exists(f):
        return ""
    t = open(f, encoding="utf-8").read()
    return " ".join(l.strip() for l in t.splitlines()
                    if l.strip() and not l.strip().isdigit() and "-->" not in l)


def table():
    out = os.path.join(R, "all.tsv")
    with open(out, "w", encoding="utf-8", newline="") as h:
        w = csv.writer(h, delimiter="\t")
        w.writerow(["id", "japanese_now", "english_now", "note"] + MODELS + HF)
        for i, src, s, e, ja, en, note in unsure():
            heard = [srt_text(os.path.join(R, m, i + ".srt")) for m in MODELS]
            for m in HF:
                f = os.path.join(R, m, i + ".txt")
                heard.append(open(f, encoding="utf-8").read().strip() if os.path.exists(f) else "")
            w.writerow([i, ja, en, note] + heard)
    print(out)


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "cut":
        cut()
    elif cmd == "whisper":
        wavs = sorted(glob.glob(os.path.join(WAV, "*.wav")))
        for m in (sys.argv[2:] or MODELS):
            print(m, asr.run(m, os.path.join(R, m), wavs), flush=True)
    elif cmd == "table":
        table()
