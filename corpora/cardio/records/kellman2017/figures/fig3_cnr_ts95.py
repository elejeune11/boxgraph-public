"""Fig. 3 right (PDF p. 6): relative CNR against [Gd], the solid line (TS = 95 ms).

Reading by the shared code in _k17.py (curve_at): the frame and dotted grid calibrate the axes
(x: frame 0 and 1, grid 0.2-0.8; y: grid 1.6-0.2 (the 2 and 1.8 lines run into the legend and are not used), frame bottom 0). The two thin grey lines are the only grey runs left in a column once the grid rows, the legend and the grid columns are masked; the lower one is the solid TS = 95 ms line (the dashed line lies above it for [Gd] > 0, or is in a gap or masked above 1.77).
"""
import importlib.util
from pathlib import Path

SPEC = {'xg': [0.2, 0.4, 0.6, 0.8], 'x_frame': (0, 1), 'yg': [1.6, 1.4, 1.2, 1, 0.8, 0.6, 0.4, 0.2], 'y_frame': (None, 0), 'color': 'grey', 'grey': 170, 'window': 14, 'skip_boxes': [(0, 1, 1.77, 2.2)], 'n': [1, 2], 'rank': -1}


def read(image, at):
    spec = importlib.util.spec_from_file_location("kellman2017_k17", Path(__file__).with_name("_k17.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.curve_at(image, at, SPEC)
