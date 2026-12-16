"""Fig. 7A (p. 14): the open diamonds, the two-time-constant fit to the -38 mV current. A diamond's hole is about twice as tall as wide.
See _fig7.py for the calibration and _marks.py for the markers; the picks only say which markers on the image belong to this reading."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig7", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig7.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)

PICKS = [(408, 380), (682, 1027), (960, 1557), (1232, 1911), (1506, 2204), (1783, 2428)]


def read(image, at):
    return _f.read_symbols(image, "open", PICKS, dmin=18, dmax=40, aspect=(1.3, 3.5))
