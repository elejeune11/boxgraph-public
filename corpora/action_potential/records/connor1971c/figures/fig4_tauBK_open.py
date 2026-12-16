"""Fig. 4 (p. 12): the open circles on the tau_BK line (from post-spike clamp data).
Calibration as fig4_tauAK: x ticks every 10 mV from -50 to +30, y ticks every 50 msec from 50 to 300 (see _cs.py). Markers: open, found and centred as in _marks.py; the picks
below only say which markers on the image belong to this reading."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_marks", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_marks.py"))
_m = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_m)

CAL = ([-50, -40, -30, -20, -10, 0, 10, 20, 30], [50, 100, 150, 200, 250, 300], {})
PICKS = [(577, 2151), (737, 2153), (993, 2148), (1223, 2153)]


def read(image, at):
    return _m.read_marks(image, CAL, "open", PICKS, dmin=18, dmax=34)
