"""Fig. 8 (p. 5): the curve labelled x = 0.8. Inside the hatched area it is the lowest line before
its steep rise near t = 1.9 (seeded at t = 1.25, z = 0.8); then its plateau near z = 12.3 (seeded at
t = 2.25, z = 12.3) and again past its crossing with the x = 2.8 curve near t = 2.7 (t = 3.0,
z = 11.7). See _bvp.py for calibration and method."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_bvp", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_bvp.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)


def read(image, at):
    segs = [(0.0, 1.7, (1.25, 0.8)), (2.0, 2.6, (2.25, 12.3)), (2.8, 3.2, (3.0, 11.7))]
    return _f.read_segments(image, at, segs, 0.5, (330.0, 420.0), 2.0, (160.0, 220.0), what="Fig. 8, x = 0.8")
