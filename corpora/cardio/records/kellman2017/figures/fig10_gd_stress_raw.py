"""Fig. 10 bottom (PDF p. 11): the thin blue line, stress [Gd] without T2* correction, around the peak.

Reading by the shared code in _k17.py (curve_at): the frame and dotted grid calibrate the axes
(x: frame left 0, grid 10-50; y: grid 4-1, frame bottom 0). The thin blue line: in columns where exactly 1 thin blue runs (2-11 px) lie outside the thick line, rank 0 from the top; read only where it is drawn apart from the thick line (around the peak).
"""
import importlib.util
from pathlib import Path

SPEC = {'xg': [10, 20, 30, 40, 50], 'x_frame': (None, None), 'yg': [4, 3, 2, 1], 'y_frame': (None, 0), 'window': 10, 'color': 'blue', 'thick': (2, 11), 'n': 1, 'rank': 0}


def read(image, at):
    spec = importlib.util.spec_from_file_location("kellman2017_k17", Path(__file__).with_name("_k17.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.curve_at(image, at, SPEC)
