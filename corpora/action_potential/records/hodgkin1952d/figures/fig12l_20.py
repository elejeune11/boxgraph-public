"""Fig. 12 lower: the trace labelled 20. See _fig12l.py."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig12l", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig12l.py"))
F = importlib.util.module_from_spec(_s)
_s.loader.exec_module(F)


def read(image, at):
    # second run below the 92 trace to 0.85 msec; the top run from its rise to its crossing with
    # the 12 trace (2.55 msec); second run below the 12 spike to 2.75 msec
    return F.read(image, at, [(0.0, 0.85, 2), (0.95, 2.5, 1), (2.62, 2.75, 2)])
