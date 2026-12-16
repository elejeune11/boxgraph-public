"""Fig. 12 upper: the curve labelled 90 (initial depolarization 90 mV). See _fig12u.py."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig12u", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig12u.py"))
F = importlib.util.module_from_spec(_s)
_s.loader.exec_module(F)


def read(image, at):
    # top curve until the 15 mV curve crosses it near 1 msec, then second from the top
    return F.read(image, at, [(0.0, 0.95, 1), (1.05, 1.5, 2)])
