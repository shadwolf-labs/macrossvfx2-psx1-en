"""The voice clip table and the clips themselves.

The main program SLPS_022.37 holds the table of every clip in VOICE.XA at $800772DC (file offset 0x66ADC):
8-byte entries {u8 channel, u8 0, u16 start (s), u16 length (s), u16 0}. The voice player (play $8004E6EC(index),
table set by $8004E690(name, table)) seeks to VOICE.XA + start*150 - 37 sectors (150 disc sectors = 1 s of one
channel at double speed), filters on file 1 / the channel, and stops after about `length` seconds.

  python -X utf8 -I tools/voiceclips.py list            -> work/voice_clips.tsv (index, channel, start, length)
  python -X utf8 -I tools/voiceclips.py cut             -> work/audio/clips/vNNN_cCC.wav (needs tools/xasplit.py
                                                           output decoded to work/audio/xa/VOICE_f1cCC.wav)
"""
import os
import struct
import sys
import wave

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paths

TABLE = 0x66ADC          # file offset in SLPS_022.37 ($800772DC)


def clips():
    d = open(os.path.join(paths.DISCDIR, "SLPS_022.37"), "rb").read()
    out = []
    i = TABLE
    while True:
        ch, z, start, length, z2 = struct.unpack_from("<BBHHH", d, i)
        if ch > 15 or z or z2 or length == 0 or start > 1000:
            break
        out.append((len(out), ch, start, length))
        i += 8
    return out


def main():
    cmd = sys.argv[1]
    cl = clips()
    if cmd == "list":
        with open(os.path.join(paths.ROOT, "work", "voice_clips.tsv"), "w") as f:
            f.write("index\tchannel\tstart_s\tlength_s\n")
            for c in cl:
                f.write("\t".join(map(str, c)) + "\n")
        print(len(cl), "clips,", sum(c[3] for c in cl), "s in all")
    elif cmd == "cut":
        out = os.path.join(paths.ROOT, "work", "audio", "clips")
        os.makedirs(out, exist_ok=True)
        src = {}
        for n, ch, start, length in cl:
            if ch not in src:
                src[ch] = wave.open(os.path.join(paths.ROOT, "work", "audio", "xa", f"VOICE_f1c{ch}.wav"))
            w = src[ch]
            rate = w.getframerate()
            a = max(0, int((start * 150 - 37) / 150 * rate))
            b = min(w.getnframes(), a + int((length + 0.5) * rate))
            w.setpos(a)
            data = w.readframes(b - a)
            with wave.open(os.path.join(out, f"v{n:03d}_c{ch:02d}.wav"), "wb") as o:
                o.setparams(w.getparams())
                o.writeframes(data)
        print(len(cl), "clips cut to", out)


if __name__ == "__main__":
    main()
