"""Fig. 10 (p. 5): the curve labelled x = 1.0, the low bump just above the t axis (seeded at t = 1.75,
z = 0.15). The t axis is calibrated from the tick labels (see _bvp.py)."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_bvp", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_bvp.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)


def read(image, at):
    segs = [(0.0, 3.0, (1.75, 0.15))]
    return _f.read_segments(image, at, segs, 1.0, (700.0, 900.0), 1.0, (280.0, 370.0), what="Fig. 10, x = 1.0",
                            t_labels=True)
