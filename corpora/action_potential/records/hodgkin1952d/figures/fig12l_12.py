"""Fig. 12 lower: the trace labelled 12. See _fig12l.py."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig12l", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig12l.py"))
F = importlib.util.module_from_spec(_s)
_s.loader.exec_module(F)


def read(image, at):
    # third run (below the 92 and 20 traces) to 1.75 msec; second run (below the 20 trace) to
    # 2.5 msec; the top run (its own spike) from 2.62 msec
    return F.read(image, at, [(0.5, 1.75, 3), (1.95, 2.5, 2), (2.62, 4.9, 1)])
