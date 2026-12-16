"""Fig. 7A (p. 14): the open squares, the two-time-constant fit to the -29 mV current.
See _fig7.py for the calibration and _marks.py for the markers; the picks only say which markers on the image belong to this reading."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig7", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig7.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)

PICKS = [(400, 133), (678, 683), (959, 1060), (1236, 1330), (1514, 1545), (1786, 1742), (2062, 1909), (2335, 2077)]


def read(image, at):
    return _f.read_symbols(image, "open", PICKS, dmin=18, dmax=40)
