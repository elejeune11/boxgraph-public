"""Fig. 5 (p. 12): the filled squares, gbar_K A_K^2(V, oo) from post-spike clamp data.
Calibration as fig5_gKA2: x ticks every 10 mV from -50 to +30, y ticks every 0.5 umho from 0.5 to 2.0 (see _cs.py). Markers: filled, found and centred as in _marks.py; the picks
below only say which markers on the image belong to this reading."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_marks", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_marks.py"))
_m = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_m)

CAL = ([-50, -40, -30, -20, -10, 0, 10, 20, 30], [0.5, 1.0, 1.5, 2.0], {})
PICKS = [(568, 2298), (826, 2143), (943, 2083), (1193, 1826)]


def read(image, at):
    return _m.read_marks(image, CAL, "filled", PICKS)
