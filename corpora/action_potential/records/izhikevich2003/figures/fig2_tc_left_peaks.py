"""Fig. 2, left TC panel: the apex of each spike, numbered from the step. y from the panel's labelled
baseline (-63 mV) and the 20 mV bar of the right TC panel; the apex row is the top of the drawn line
plus half its width."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_tc", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_tc.py"))
_m = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_m)
TC = _m.TC


def read(image, at):
    T = TC(image)
    out = []
    for i, (col, row, _) in enumerate(T.spikes("left"), start=1):
        y, lo, hi = T.volts(row + T.lw / 2, "left", -63, T.lw / 2)
        out.append({"x": i, "y": y, "lo": lo, "hi": hi, "px": [col, row + T.lw / 2], "note": "spike %d apex" % i})
    return out
