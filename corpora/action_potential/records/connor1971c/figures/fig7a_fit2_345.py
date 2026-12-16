"""Fig. 7A (p. 14): the filled squares, the two-time-constant fit to the -34.5 mV current.
See _fig7.py for the calibration and _marks.py for the markers; the picks only say which markers on the image belong to this reading."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig7", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig7.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)

PICKS = [(404, 263), (678, 871), (958, 1316), (1234, 1637), (1512, 1866), (1784, 2053), (2061, 2214), (2334, 2347)]


def read(image, at):
    return _f.read_symbols(image, "filled", PICKS)
