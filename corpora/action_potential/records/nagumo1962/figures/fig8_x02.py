"""Fig. 8 (p. 5): the curve labelled x = 0.2. Inside the hatched area it is the second line from the
top (seeded at t = 1.0, z = 2.4); it leaves the x = 0 curve near t = 1.5, peaks near z = 8.7 and
falls to about 5 at its end (seeded at t = 2.75, z = 6.0). See _bvp.py for calibration and method."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_bvp", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_bvp.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)


def read(image, at):
    segs = [(0.0, 1.4, (1.0, 2.4)), (1.6, 3.2, (2.75, 6.0))]
    return _f.read_segments(image, at, segs, 0.5, (330.0, 420.0), 2.0, (160.0, 220.0), what="Fig. 8, x = 0.2")
