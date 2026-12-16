"""Fig. 1 (p. 4), column B (in tetrodotoxin 3 x 10^-8 gm/ml): most inward membrane current early in each clamp step, from the holding current.
See _fig1.py for the calibration and the method."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig1", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig1.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)


def read(image, at):
    return _f.read_current(image, at, 1, "early", "early current B")
