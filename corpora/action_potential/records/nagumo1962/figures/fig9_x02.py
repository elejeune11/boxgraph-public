"""Fig. 9 (p. 5): the curve labelled x = 0.2, peaking near z = 14.3 (seeded at t = 0.5, z = 14.3).
See _bvp.py for calibration and method."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_bvp", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_bvp.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)


def read(image, at):
    segs = [(0.0, 0.85, (0.5, 14.3))]
    return _f.read_segments(image, at, segs, 0.2, (380.0, 470.0), 2.0, (180.0, 240.0), what="Fig. 9, x = 0.2")
