"""A full test disc: all English pictures, voice + movie subtitles, title credit.

  python -X utf8 tools/build_all.py t13       -> test disc test_t13/ (build_disc adds "test_")
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import allpics
import build_disc
import titlepic
import voicesubs

if __name__ == "__main__":
    out = {}
    for fs in (allpics.files(), voicesubs.files(), titlepic.files()):
        assert not set(fs) & set(out), "two tools change the same file: %s" % (set(fs) & set(out))
        out.update(fs)
    build_disc.build(sys.argv[1], out)
