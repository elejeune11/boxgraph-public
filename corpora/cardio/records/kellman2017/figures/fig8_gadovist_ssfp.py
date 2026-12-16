"""Fig. 8 bottom right (PDF p. 9, GADOVIST SSFP): blue open circles, measured [Gd], TS = 95 ms.

Reading by the shared code in _k17.py (markers_at): the frame and dotted grid calibrate the axes
(x: frame left 0, grid 0.5 and 1; y: grid 1-0.2, frame bottom 0); the open circles of one colour are found by a ring-shaped matched filter whose radius is
fitted from the image, with the circle centre searched in the column of each x position (the true
[Gd] of the phantom) and over all rows. The interval is the run of rows whose ring score is within
0.10 of the peak, plus the calibration misfit.
"""
import importlib.util
from pathlib import Path

SPEC = {'xg': [0.5, 1], 'x_frame': (0, None), 'yg': [1, 0.8, 0.6, 0.4, 0.2], 'y_frame': (None, 0), 'r_frac': (0.012, 0.03), 'color': 'blue'}


def read(image, at):
    spec = importlib.util.spec_from_file_location("kellman2017_k17", Path(__file__).with_name("_k17.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.markers_at(image, at, SPEC)
