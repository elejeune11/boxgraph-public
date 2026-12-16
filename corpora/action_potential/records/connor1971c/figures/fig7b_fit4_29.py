"""Fig. 7B (p. 14): the open circles, the fourth-power fit to the -29 mV (top) current.
See _fig7.py for the calibration and _marks.py for the markers; the picks only say which markers on the image belong to this reading."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig7", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig7.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)

PICKS = [(390, 151), (664, 626), (944, 1022), (1216, 1380), (1493, 1700), (1768, 1992), (2044, 2252)]


def read(image, at):
    return _f.read_symbols(image, "open", PICKS, dmin=18, dmax=40)
