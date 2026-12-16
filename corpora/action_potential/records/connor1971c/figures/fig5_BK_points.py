"""Fig. 5 (p. 12): the open circles, B_K(V, oo) (the 0 mV marker is shared with the squares).
Calibration as fig5_gKA2: x ticks every 10 mV from -50 to +30, y ticks every 0.5 umho from 0.5 to 2.0 (see _cs.py). Markers: open, found and centred as in _marks.py; the picks
below only say which markers on the image belong to this reading."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_marks", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_marks.py"))
_m = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_m)

CAL = ([-50, -40, -30, -20, -10, 0, 10, 20, 30], [0.5, 1.0, 1.5, 2.0], {})
PICKS = [(820, 2380), (945, 2302), (1208, 2076), (1542, 1742), (1943, 1165), (2101, 959)]


def read(image, at):
    return _m.read_marks(image, CAL, "open", PICKS, dmin=18, dmax=34)
