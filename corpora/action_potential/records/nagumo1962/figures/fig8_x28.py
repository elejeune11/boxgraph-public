"""Fig. 8 (p. 5): the curve labelled x = 2.8: low inside the hatched area before its steep rise near
t = 2.45 (seeded at t = 2.3, z = 0.6), then its plateau near z = 12.4 (seeded at t = 3.0, z = 12.4).
See _bvp.py for calibration and method."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_bvp", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_bvp.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)


def read(image, at):
    segs = [(2.1, 2.4, (2.3, 0.6)), (2.6, 3.2, (3.0, 12.4))]
    return _f.read_segments(image, at, segs, 0.5, (330.0, 420.0), 2.0, (160.0, 220.0), what="Fig. 8, x = 2.8")
