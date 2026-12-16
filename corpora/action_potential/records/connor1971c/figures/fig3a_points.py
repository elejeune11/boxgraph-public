"""Fig. 3A (p. 9): the open circles, measured B_A(V, oo).
Calibration as fig3a_BA: x ticks -90 ... -40 mV, y ticks 0.2 ... 1.0 (see _cs.py). Markers: open, found and centred as in _marks.py; the picks
below only say which markers on the image belong to this reading."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_marks", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_marks.py"))
_m = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_m)

CAL = ([-90, -80, -70, -60, -50, -40], [0.2, 0.4, 0.6, 0.8, 1.0], {'x_skip_yaxis': True})
PICKS = [(420, 579), (607, 636), (825, 742), (1109, 959), (1279, 1145), (1454, 1439), (1614, 1756), (1708, 1919), (1804, 2030), (1974, 2096)]


def read(image, at):
    return _m.read_marks(image, CAL, "open", PICKS, dmin=10, dmax=34)
