"""Fig. 12 upper: the curve labelled 6 (initial depolarization 6 mV, below threshold), from where
it leaves the 7 mV curve. See _fig12u.py."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig12u", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig12u.py"))
F = importlib.util.module_from_spec(_s)
_s.loader.exec_module(F)


def read(image, at):
    # third run (below the 15 and 7 mV curves) to 3.25 msec; second run (below the 7 mV curve,
    # above the positive phase of the 15 mV curve) from 3.55 msec
    return F.read(image, at, [(1.5, 3.25, 3), (3.55, 4.1, 2)])
