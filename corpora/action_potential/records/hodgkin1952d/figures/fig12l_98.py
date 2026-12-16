"""Fig. 12 lower: the trace labelled 9.8 (below threshold). See _fig12l.py."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig12l", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig12l.py"))
F = importlib.util.module_from_spec(_s)
_s.loader.exec_module(F)


def read(image, at):
    # fourth run (below the 92, 20 and 12 traces) to 1.75 msec; third run (below the 20 and 12
    # traces) from 2.2 to 2.6 msec; second run (below the 12 spike, above the baseline) from 3.0
    return F.read(image, at, [(0.5, 1.75, 4), (2.2, 2.6, 3), (3.0, 4.4, 2)])
