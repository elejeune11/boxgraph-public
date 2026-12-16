"""Fig. 12 upper: the curve labelled 15 (initial depolarization 15 mV). See _fig12u.py."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig12u", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig12u.py"))
F = importlib.util.module_from_spec(_s)
_s.loader.exec_module(F)


def read(image, at):
    # below the 90 mV curve until ~1 msec; the top curve from its peak to its crossing with the
    # 7 mV curve (2.9 msec); below the 7 mV spike to 3.25 msec; the lowest run (the positive
    # phase below the axis) from 3.55 msec
    return F.read(image, at, [(0.0, 0.85, 2), (1.05, 2.85, 1), (3.05, 3.25, 2), (3.55, 6.2, -1)])
