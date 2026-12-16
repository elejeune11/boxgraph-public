"""Fig. 2 (p. 8): the filled circles, measured A_I^3(V, oo).
Calibration as fig2_BI: x ticks -40 ... +20 mV, y ticks left of the frame every 0.1 from 0.1 to 1 (see _cs.py). Markers: filled, found and centred as in _marks.py; the picks
below only say which markers on the image belong to this reading."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_marks", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_marks.py"))
_m = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_m)

CAL = ([-40, -30, -20, -10, 0, 10, 20], [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0], {'x_skip_yaxis': True, 'x_side': 'both'})
PICKS = [(1175, 2646), (1379, 2634), (1574, 2589), (1772, 2469), (1873, 2253), (1873, 2317), (1977, 1968), (2029, 1790), (2133, 1581), (2233, 1360), (2426, 1006), (2681, 636), (2870, 382), (3132, 239), (3480, 211), (3840, 133)]


def read(image, at):
    return _m.read_marks(image, CAL, "filled", PICKS, core_min=14)
