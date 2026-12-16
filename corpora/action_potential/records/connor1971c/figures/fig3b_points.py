"""Fig. 3B (p. 9): the open circles, measured gbar_A A_A^4(V, oo).
Calibration as fig3b_gAA4: x ticks -50 ... -20 mV, y ticks 2 ... 12 umho (see _cs.py). Markers: open, found and centred as in _marks.py; the picks
below only say which markers on the image belong to this reading."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_marks", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_marks.py"))
_m = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_m)

CAL = ([-50, -40, -30, -20], [2, 4, 6, 8, 10, 12], {'x_skip_yaxis': True})
PICKS = [(673, 2032), (799, 1879), (958, 1697), (1050, 1547), (1179, 1382), (1302, 1148), (1366, 998), (1585, 535)]


def read(image, at):
    return _m.read_marks(image, CAL, "open", PICKS, dmin=18, dmax=34)
