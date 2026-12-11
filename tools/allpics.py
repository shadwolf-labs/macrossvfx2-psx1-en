"""All translated pictures for a disc build: {disc path: bytes}.

  python -X utf8 -c "import sys; sys.path.insert(0,'tools'); import allpics, build_disc; build_disc.build('NAME', allpics.files())"
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import brfpics
import linepics
import personalpic
import planepics


def files(log=lambda s: None):
    out = {}
    for m in (brfpics, planepics, linepics, personalpic):
        fs, _ = m.files(log=log)
        assert not set(fs) & set(out), "two tools change the same file"
        out.update(fs)
    return out
