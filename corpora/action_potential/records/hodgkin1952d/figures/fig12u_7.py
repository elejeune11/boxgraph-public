"""Fig. 12 upper: the curve labelled 7 (initial depolarization 7 mV), from where it leaves the
6 mV curve. See _fig12u.py."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig12u", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig12u.py"))
F = importlib.util.module_from_spec(_s)
_s.loader.exec_module(F)


def read(image, at):
    # second run (below the falling 15 mV curve, above the 6 mV curve) to 2.85 msec; the top run
    # from 3.05 msec
    return F.read(image, at, [(1.5, 2.85, 2), (3.05, 4.9, 1)])
