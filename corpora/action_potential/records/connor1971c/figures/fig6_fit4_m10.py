"""Fig. 6 (p. 13): the open circles by the upper trace, the fourth-power prediction (-10 mV).
See _fig6.py for the calibration (scale bars; origin at the frame lines, assumed) and _marks.py for the markers; the picks only say which markers on the image belong to this reading."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig6", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig6.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)

PICKS = [(540, 2900), (940, 2422), (1340, 1764), (1747, 1142), (2144, 684), (2546, 388), (2944, 204), (3344, 98)]


def read(image, at):
    return _f.read_symbols(image, "open", PICKS, dmin=18, dmax=40, reach=20)
