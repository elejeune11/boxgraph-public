"""Fig. 1B (p. 6): the open circles, measured tau_AI.
Calibration as fig1b_tauAI: x ticks -40 ... +30 mV, y ticks on the axis at 0 mV, 2 ... 10 msec (see _cs.py). Markers: open, found and centred as in _marks.py; the picks
below only say which markers on the image belong to this reading."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_marks", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_marks.py"))
_m = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_m)

CAL = ([-40, -30, -20, -10, 0, 10, 20, 30], [2, 4, 6, 8, 10], {})
PICKS = [(915, 119), (1331, 532), (1590, 1350), (1733, 1683), (1858, 1958), (2195, 2009), (2882, 2174)]


def read(image, at):
    return _m.read_marks(image, CAL, "open", PICKS, dmin=24, dmax=40)
