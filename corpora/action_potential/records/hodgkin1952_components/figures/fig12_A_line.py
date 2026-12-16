"""Fig. 12, line A as drawn: a straight line fitted through the centre of its ink."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig12", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig12.py"))
F = importlib.util.module_from_spec(_s)
_s.loader.exec_module(F)
H = F.H


def read(image, at):
    fr, cal = F.setup(image)
    line = H.fit_line(fr, (420, 1790), (1820, 442), band=12, max_run=24)
    return H.finish(fr, H.line_reading(cal, line, [float(a) for a in at], "line A"))
