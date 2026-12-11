"""Build a test disc: a NEW copy of the original image with some files replaced. The original is only read.
(Copied from Macross Plus tools/build_disc.py and adapted to this three-track disc.)

  python -I tools/build_disc.py NAME [--put DISC_PATH=LOCAL_FILE ...] [--move DISC_PATH ...] [--all]
      (DISC_PATH like DATA00/BRF/IMGMSN01.TIX)  -> test_NAME/VFX2_NAME (Track 1/2/3).bin, .cue
      --all rewrites every data file unchanged (a check: the result must equal the original)

As a library: build(name, files={"/DATA00/IMAGE040.TIX": bytes, ...}, move=set()) -> path of the .cue

- A new file (path not on the disc, in an existing folder) gets a directory record and goes to the end.
- A replaced file that fits in its original sectors (or has free room after it) is written in place (rest of its
  last sector zeroed).
- A file that grows (or is listed in move) goes into the unused sectors at the end of the data track (after
  VOICE.XA, the last file: 150 sectors on the original). The data track keeps its exact size. Tracks 2 and 3 (CD
  audio) are copied unchanged.
- The directory records (start sector, size) are updated. The game opens every file by name (CdSearchFile; no
  position table in the program, checked 2026-12-10), so it finds them.
- Exception: the stage code files DATAnn/MODULEnn.BIN are listed in the main program SLPS_022.37 with their size
  and load address (table near file offset 0x72600). Changing one of them is refused here until that is handled.
- Only Form 1 data files can be replaced (not VOICE.XA / the STR movies). Every written sector gets a correct
  header, subheader (data; last sector = end of file) and EDC/ECC (tools/cdsector.py).
"""
import os
import re
import shutil
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paths
from cdsector import fix_form1

SECTOR = 2352
TRACK1_SECTORS = 183192          # length of the data track (original Track 1 .bin)


def msf(lba):
    a = lba + 150
    bcd = lambda v: (v // 10) << 4 | v % 10
    return bytes((bcd(a // 4500), bcd(a // 75 % 60), bcd(a % 75), 2))


def make_sector(lba, data, last):
    s = bytearray(SECTOR)
    s[0:12] = b"\x00" + b"\xff" * 10 + b"\x00"
    s[12:16] = msf(lba)
    sub = bytes((0, 0, 0x89 if last else 0x08, 0))
    s[16:24] = sub + sub
    s[24:24 + len(data)] = data
    return fix_form1(s)


class Image:
    def __init__(self, path):
        self.f = open(path, "r+b")

    def raw(self, lba):
        self.f.seek(lba * SECTOR)
        return bytearray(self.f.read(SECTOR))

    def put(self, lba, sector):
        self.f.seek(lba * SECTOR)
        self.f.write(sector)

    def user(self, lba):
        return self.raw(lba)[24:24 + 2048]

    def records(self):
        """{path: (dir_sector, offset_in_sector, lba, size)} for every file."""
        out = {}
        pvd = self.user(16)
        root = pvd[156:156 + 34]

        def walk(rec, path):
            lba, size = struct.unpack_from("<I", rec, 2)[0], struct.unpack_from("<I", rec, 10)[0]
            for k in range((size + 2047) // 2048):
                sec = self.user(lba + k)
                pos = 0
                while pos < 2048 and sec[pos]:
                    n = sec[pos]
                    r = sec[pos:pos + n]
                    name = r[33:33 + r[32]]
                    if name not in (b"\x00", b"\x01"):
                        full = path + "/" + name.decode("ascii").split(";")[0]
                        if r[25] & 2:
                            walk(r, full)
                        else:
                            out[full] = (lba + k, pos, struct.unpack_from("<I", r, 2)[0],
                                         struct.unpack_from("<I", r, 10)[0])
                    pos += n
        walk(root, "")
        return out

    def set_record(self, rec, lba, size):
        dsec, pos = rec[0], rec[1]
        s = self.raw(dsec)
        o = 24 + pos
        struct.pack_into("<I", s, o + 2, lba)
        struct.pack_into(">I", s, o + 6, lba)
        struct.pack_into("<I", s, o + 10, size)
        struct.pack_into(">I", s, o + 14, size)
        self.put(dsec, fix_form1(s))

    def add_record(self, dsec, like, name, lba, size):
        """Add a file record (name like "SUBTITLE.BIN") to the directory sector dsec, copying the date, flags and XA
        fields of the record `like` (a sibling); records stay sorted by name and must fit the sector."""
        s = self.raw(dsec)
        sec = s[24:24 + 2048]
        recs, pos = [], 0
        while pos < 2048 and sec[pos]:
            recs.append(bytes(sec[pos:pos + sec[pos]]))
            pos += sec[pos]
        tmpl = next(r for r in recs if r[33:33 + r[32]].split(b";")[0] == like.encode())
        nm = (name.upper() + ";1").encode("ascii")
        su = tmpl[33 + tmpl[32] + (1 - tmpl[32] % 2):]          # system use (XA) area of the sibling
        r = bytearray(tmpl[:33]) + nm + (b"\x00" if len(nm) % 2 == 0 else b"") + su
        r[0] = len(r)
        r[32] = len(nm)
        struct.pack_into("<I", r, 2, lba)
        struct.pack_into(">I", r, 6, lba)
        struct.pack_into("<I", r, 10, size)
        struct.pack_into(">I", r, 14, size)
        key = lambda x: (x[32] != 1 or x[33] > 1, x[33:33 + x[32]])   # "." and ".." first, then by name
        recs = sorted(recs + [bytes(r)], key=key)
        body = b"".join(recs)
        assert len(body) <= 2048, "directory sector full"
        s[24:24 + 2048] = body + bytes(2048 - len(body))
        self.put(dsec, fix_form1(s))

    def write_file(self, lba, data):
        n = max(1, (len(data) + 2047) // 2048)
        for k in range(n):
            self.put(lba + k, make_sector(lba + k, data[k * 2048:(k + 1) * 2048], k == n - 1))


def img_read(img, rec):
    lba, size = rec[2], rec[3]
    return b"".join(bytes(img.user(lba + k)) for k in range((size + 2047) // 2048))[:size]


def build(name, files=None, move=(), log=print):
    norm = lambda p: "/" + p.replace("\\", "/").lstrip("/")
    files = {norm(k): v for k, v in (files or {}).items()}
    move = {norm(m) for m in move}
    out_dir = os.path.join(paths.ROOT, "test_" + name)
    os.makedirs(out_dir, exist_ok=True)
    base = os.path.join(out_dir, f"VFX2_{name}")
    out_bin = base + " (Track 1).bin"
    shutil.copyfile(paths.BIN, out_bin)
    os.chmod(out_bin, 0o644)
    for src, k in ((paths.BIN2, 2), (paths.BIN3, 3)):
        dst = base + f" (Track {k}).bin"
        if not os.path.exists(dst):
            shutil.copyfile(src, dst)
            os.chmod(dst, 0o644)
    img = Image(out_bin)
    recs = img.records()
    free = max(r[2] + (r[3] + 2047) // 2048 for r in recs.values() if r[2] < TRACK1_SECTORS)
    end = TRACK1_SECTORS
    used = {p: (r[2], (r[3] + 2047) // 2048) for p, r in recs.items() if r[2] < TRACK1_SECTORS}

    def room_after(path, n):
        """True if `path` can take n sectors at its own position (no other file in the way, e.g. after a move)."""
        lba = used[path][0]
        return lba + n <= free and all(q == path or l + k <= lba or l >= lba + n for q, (l, k) in used.items())

    # moved files first: a file may then grow into the sectors they leave free
    for path in sorted(set(files) - set(recs)):   # new files: a record in an existing directory, data at the end
        d, nm = path.rsplit("/", 1)
        sib = sorted(p for p in recs if p.rsplit("/", 1)[0] == d)
        if not sib:
            raise SystemExit(f"{path}: new file in a directory without files")
        data = files.pop(path)
        n = (len(data) + 2047) // 2048
        if free + n > end:
            raise SystemExit(f"no room for {path} ({n} sectors, {end - free} free)")
        img.write_file(free, data)
        img.add_record(recs[sib[0]][0], sib[0].rsplit("/", 1)[1], nm, free, len(data))
        used[path] = (free, n)
        log(f"{path}: {len(data)} bytes, new file at {free}")
        free += n
    recs = img.records()
    for path in sorted(set(move)) + sorted(set(files) - set(move)):
        if path not in recs:
            raise SystemExit(f"{path}: no such file on the disc")
        rec = recs[path]
        if rec[2] >= TRACK1_SECTORS:
            raise SystemExit(f"{path} is on an audio track")
        if path.upper().endswith((".XA", ".STR")):
            raise SystemExit(f"{path} is streamed (Form 2): cannot be replaced by this tool")
        data = files[path] if path in files else img_read(img, rec)
        if re.search(r"/MODULE\d\d\.BIN$", path, re.I) and len(data) != rec[3]:
            raise SystemExit(f"{path}: size change of a stage code file (listed in SLPS_022.37) not handled yet")
        old_n = (rec[3] + 2047) // 2048
        n = (len(data) + 2047) // 2048
        if path not in move and (n <= old_n or room_after(path, n)):
            img.write_file(rec[2], data)
            for k in range(n, old_n):  # sectors no longer used: keep them as zeroed data sectors
                img.put(rec[2] + k, make_sector(rec[2] + k, b"", False))
            img.set_record(rec, rec[2], len(data))
            used[path] = (rec[2], n)
            log(f"{path}: {len(data)} bytes in place at {rec[2]}")
        else:
            if free + n > end:
                raise SystemExit(f"no room for {path} ({n} sectors, {end - free} free)")
            img.write_file(free, data)
            img.set_record(rec, free, len(data))
            for k in range(old_n):  # blank the old copy, so nothing can still read it by a fixed position
                img.put(rec[2] + k, make_sector(rec[2] + k, b"", k == old_n - 1))
            used[path] = (free, n)
            log(f"{path}: {len(data)} bytes moved {rec[2]} -> {free}")
            free += n
    img.f.close()
    cue = base + ".cue"
    b1, b2, b3 = (os.path.basename(base + f" (Track {k}).bin") for k in (1, 2, 3))
    with open(cue, "w") as c:
        c.write(f'FILE "{b1}" BINARY\n  TRACK 01 MODE2/2352\n    INDEX 01 00:00:00\n'
                f'FILE "{b2}" BINARY\n  TRACK 02 AUDIO\n    INDEX 00 00:00:00\n    INDEX 01 00:03:00\n'
                f'FILE "{b3}" BINARY\n  TRACK 03 AUDIO\n    INDEX 00 00:00:00\n    INDEX 01 00:03:00\n')
    return cue


def main():
    a = sys.argv[1:]
    name = a.pop(0)
    files, move = {}, set()
    while a:
        k = a.pop(0)
        if k == "--put":
            p, local = a.pop(0).split("=", 1)
            files[p] = open(local, "rb").read()
        elif k == "--move":
            move.add(a.pop(0))
        elif k == "--all":
            for root, _, names in os.walk(paths.DISCDIR):
                for n in names:
                    if not n.upper().endswith((".STR", ".XA", ".DA")):
                        rel = os.path.relpath(os.path.join(root, n), paths.DISCDIR).replace(os.sep, "/")
                        files[rel] = open(os.path.join(root, n), "rb").read()
    print(build(name, files, move, log=lambda s: None))


if __name__ == "__main__":
    main()
