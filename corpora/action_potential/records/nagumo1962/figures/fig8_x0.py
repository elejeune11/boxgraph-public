"""Fig. 8 (p. 5): the curve labelled x = 0 (the boundary input F(t)), the upper outline of the hatched
area. Seeded on its rising side (t = 1.0, z = 3.8) and again past the point near t = 1.5 where the
x = 0.2 curve leaves it (t = 2.0, z = 3.4), and past the steep x = 2.8 curve (t = 2.75, z = 0.4). See _bvp.py for calibration and method."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_bvp", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_bvp.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)


def read(image, at):
    segs = [(0.0, 1.45, (1.0, 3.8)), (1.55, 2.4, (2.0, 3.4)), (2.6, 3.0, (2.75, 0.4))]
    return _f.read_segments(image, at, segs, 0.5, (330.0, 420.0), 2.0, (160.0, 220.0), what="Fig. 8, x = 0")
