"""Fig. 10 bottom (PDF p. 11, Stress/Rest LUT corrected): estimated AIF [Gd] against time, the thick blue stress line (with T2* correction).

Reading by the shared code in _k17.py (curve_at): the frame and dotted grid calibrate the axes
(x: frame left 0, grid 10-50; y: grid 4-1, frame bottom 0). The thick blue line is the one blue run 13 px thick or more in a column once grid rows, grid columns and the legend are masked (the thin lines are 4-10 px; where they run inside the thick line they are part of it).
"""
import importlib.util
from pathlib import Path

SPEC = {'xg': [10, 20, 30, 40, 50], 'x_frame': (None, None), 'yg': [4, 3, 2, 1], 'y_frame': (None, 0), 'window': 10, 'color': 'blue', 'thick': (13, 400), 'n': 1, 'rank': 0}


def read(image, at):
    spec = importlib.util.spec_from_file_location("kellman2017_k17", Path(__file__).with_name("_k17.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.curve_at(image, at, SPEC)
