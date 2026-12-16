"""Fig. 1A (p. 6): the open circles, measured tau_BI.
Calibration as fig1a_tauBI: x ticks -40 ... +30 mV, y ticks on the axis at 0 mV, 20 ... 80 msec (see _cs.py). Markers: open, found and centred as in _marks.py; the picks
below only say which markers on the image belong to this reading."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_marks", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_marks.py"))
_m = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_m)

CAL = ([-40, -30, -20, -10, 0, 10, 20, 30], [20, 40, 60, 80], {})
PICKS = [(852, 125), (1169, 716), (1331, 1207), (1569, 1558), (2080, 1613), (2864, 1618)]


def read(image, at):
    return _m.read_marks(image, CAL, "open", PICKS, dmin=24, dmax=40)
