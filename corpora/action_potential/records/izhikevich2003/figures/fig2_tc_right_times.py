"""Fig. 2, right TC panel: the time of each spike's apex of the rebound burst after the current step,
numbered from the step. x scale from the 40 ms bar; time zero at the riser of the current step drawn
below the trace."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_tc", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_tc.py"))
_m = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_m)
TC = _m.TC


def read(image, at):
    T = TC(image)
    out = []
    for i, (col, row, _) in enumerate(T.spikes("right"), start=1):
        y, lo, hi = T.times(col, "right", 3)
        out.append({"x": i, "y": y, "lo": lo, "hi": hi, "px": [col, row], "note": "spike %d" % i})
    return out
