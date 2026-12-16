"""Fig. 2 (p. 8): the open circles, measured B_I(V, oo).
Calibration as fig2_BI: x ticks -40 ... +20 mV, y ticks left of the frame every 0.1 from 0.1 to 1 (see _cs.py). Markers: open, found and centred as in _marks.py; the picks
below only say which markers on the image belong to this reading."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_marks", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_marks.py"))
_m = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_m)

CAL = ([-40, -30, -20, -10, 0, 10, 20], [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0], {'x_skip_yaxis': True, 'x_side': 'both'})
PICKS = [(327, 152), (517, 172), (742, 266), (973, 397), (1088, 608), (1244, 836), (1372, 1140), (1481, 1595), (1617, 1984), (1728, 2420), (1859, 2626)]


def read(image, at):
    return _m.read_marks(image, CAL, "open", PICKS, dmin=24, dmax=40)
