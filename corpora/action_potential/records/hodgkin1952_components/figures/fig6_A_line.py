"""Fig. 6, line A as drawn: a straight line fitted through the centre of its ink, read
near its lower end, where it meets curve alpha."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig6", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig6.py"))
F = importlib.util.module_from_spec(_s)
_s.loader.exec_module(F)
H = F.H


def read(image, at):
    fr, cal = F.setup(image)
    # seed points at the two ends of line A; markers and crossings are skipped by run length
    line = H.fit_line(fr, (580, 2061), (2170, 769), band=12, max_run=24)
    return H.finish(fr, H.line_reading(cal, line, [float(a) for a in at], "line A"))
