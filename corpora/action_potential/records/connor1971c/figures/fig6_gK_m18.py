"""Fig. 6 (p. 13): the lower continuous trace, g_K during the step from -40 to -18 mV.
See _fig6.py for the calibration (scale bars; origin at the frame lines, assumed) and _cs.py for following the line."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig6", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig6.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)

SEEDS = [(1949, 2375)]


def read(image, at):
    return _f.read_curve(image, at, SEEDS)
