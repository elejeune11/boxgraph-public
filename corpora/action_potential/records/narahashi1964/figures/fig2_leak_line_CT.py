"""Fig. 2 (p. 5): the upper straight leakage line right of EM = 0, where the solid (before)
and dotted (in tetrodotoxin) lines are drawn on top of each other. See _fig2.py
(leak_lines) for the calibration and the method."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig2", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig2.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)


def read(image, at):
    return _f.read_leak(image, at, 0, "leakage line, solid and dotted together")
