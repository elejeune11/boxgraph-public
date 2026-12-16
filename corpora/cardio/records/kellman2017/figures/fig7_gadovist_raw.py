"""Fig. 7 right (PDF p. 9, GADOVIST): red open circles, [Gd] measured without T2* correction.

Reading by the shared code in _k17.py (markers_at): the frame and dotted grid calibrate the axes
(x: frame left 0, grid 2-10, frame right 11; y: frame top 11, grid 10-1, frame bottom 0); the open circles of one colour are found by a ring-shaped matched filter whose radius is
fitted from the image, with the circle centre searched in the column of each x position (the true
[Gd] of the phantom) and over all rows. The interval is the run of rows whose ring score is within
0.10 of the peak, plus the calibration misfit.
"""
import importlib.util
from pathlib import Path

SPEC = {'xg': [2, 4, 6, 8, 10], 'x_frame': (0, 11), 'yg': [10, 9, 8, 7, 6, 5, 4, 3, 2, 1], 'y_frame': (11, 0), 'r_frac': (0.008, 0.02), 'color': 'red'}


def read(image, at):
    spec = importlib.util.spec_from_file_location("kellman2017_k17", Path(__file__).with_name("_k17.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.markers_at(image, at, SPEC)
