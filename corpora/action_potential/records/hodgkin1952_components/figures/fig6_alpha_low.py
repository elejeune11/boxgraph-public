"""Fig. 6, curve alpha below the V axis: the short straight stroke from the cross at about
-101 mV down to line A, fitted as a line between the cross's arms and the join with A."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig6", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig6.py"))
F = importlib.util.module_from_spec(_s)
_s.loader.exec_module(F)
H = F.H


def read(image, at):
    fr, cal = F.setup(image)
    line = H.fit_line(fr, (604, 2014), (636, 1930), band=14)
    return H.finish(fr, H.line_reading(cal, line, [float(a) for a in at], "curve alpha, lower stroke"))
