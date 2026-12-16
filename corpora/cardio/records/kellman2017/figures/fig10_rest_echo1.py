"""Fig. 10 middle (PDF p. 11, Rest Signals): the thin solid echo 1 line, around the peak.

Reading by the shared code in _k17.py (curve_at): the frame and dotted grid calibrate the axes
(x: frame left 0, grid 10-50; y: frame top 0.6, grid 0.5-0.1, frame bottom 0). The thin dark line: in columns where exactly 2 thin dark runs (2-11 px) lie outside the thick line, rank 0 from the top; read only where it is drawn apart from the thick line (around the peak, above the dotted echo 2 line).
"""
import importlib.util
from pathlib import Path

SPEC = {'xg': [10, 20, 30, 40, 50], 'x_frame': (None, None), 'yg': [0.5, 0.4, 0.3, 0.2, 0.1], 'y_frame': (0.6, 0), 'window': 10, 'color': 'dark', 'thick': (2, 11), 'n': 2, 'rank': 0}


def read(image, at):
    spec = importlib.util.spec_from_file_location("kellman2017_k17", Path(__file__).with_name("_k17.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.curve_at(image, at, SPEC)
