"""Fig. 7A (p. 14): the middle continuous curve, transient current after a post-spike clamp to -34.5 mV.
See _fig7.py for the calibration and _cs.py for following the line (from one seed per stretch, each kept to its own time range: the curves come close below 50 msec, so the first stretch is followed only up to 47 msec)."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig7", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig7.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)

SEEDS = [(546, 639, 10, 47), (1369, 1751, 47, 400)]


def read(image, at):
    return _f.read_curve(image, at, SEEDS)
