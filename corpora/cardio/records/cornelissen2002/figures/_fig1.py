"""Fig. 1 (PDF p. 3): diameter-tension relations of the 255-um vessel unit.

Calibration from the image: x axis = lowest long dark row, its outward tick marks below it matched to
the labels 0.0 ... 1.0; y axis = leftmost long dark column, its long outward ticks matched to 0, 1, 2.
Three curves in the same black ink, each followed from a seed point with the shared tracer (_common.py):
  sum   T*pas + T*max (the upper steep curve)
  pas   T*pas (the curve rising steeply near d* = 1)
  lap   T*laplace at 60 mmHg (the straight line from the origin)
The x positions read keep away from the crossings and from the brace at d* = 0.83-0.85.
"""
import importlib.util
from pathlib import Path

_s = importlib.util.spec_from_file_location("cornelissen2002_common", Path(__file__).with_name("_common.py"))
C = importlib.util.module_from_spec(_s)
_s.loader.exec_module(C)

SEEDS = {"sum": (0.8, 1.6), "pas": (0.9, 0.26), "lap": (0.3, 0.18)}


def read_spec(image, at, which):
    d = C.dark(image)
    xrows, ycols = C.axes_lines(d)
    H, W = d.shape
    tx = C.major(C.ticks_x(d, xrows, ycols[0] - 6, W, "out"))
    ty = C.major(C.ticks_y(d, ycols, 0, xrows[1] + 6, "out"))
    xa = C.axis(tx, [0.0, 0.2, 0.4, 0.6, 0.8, 1.0], what="x")
    ya = C.axis(sorted(ty, reverse=True), [0.0, 1.0, 2.0], what="y")
    mask = d.copy()
    mask[:, : ycols[1] + 3] = False
    mask[xrows[0] - 3:, :] = False
    return C.trace_read(mask, xa, ya, at, SEEDS[which])
