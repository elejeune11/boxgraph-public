"""Fig. 9 (p. 5): the curve labelled x = 0.8, the lowest of the three, rising to about 12.3: seeded on
its steep rise (t = 0.4, z = 6.2), near the end of the label arrow (t = 0.6, z = 11.4) and past its
crossings with the x = 0 and x = 0.2 curves near t = 0.7 (t = 0.8, z = 12.3). See _bvp.py for calibration and method."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_bvp", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_bvp.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)


def read(image, at):
    segs = [(0.25, 0.45, (0.4, 6.2)), (0.5, 0.65, (0.6, 11.4)), (0.75, 0.85, (0.8, 12.3))]
    return _f.read_segments(image, at, segs, 0.2, (380.0, 470.0), 2.0, (180.0, 240.0), what="Fig. 9, x = 0.8")
