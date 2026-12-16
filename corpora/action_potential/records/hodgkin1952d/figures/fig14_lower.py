"""Fig. 14 lower (p. 28, printed sideways): tracing of a membrane action potential recorded at
20.5 degC (axon 11), -V against t. The crop is turned 90 deg clockwise (_ap turn). On the turned
crop: the -V scale bar on the left (ticks every 10 mV, labels 0, 50, 100; all 11 matched);
the baseline with time marks 1, 2, 3 msec pointing up; the 90 mV calibration line across the top
(found and removed, strip_line). The baseline rises by ~1.4 mV per msec to the right (curvature of
the record, as in Figs. 12 and 13; the upper curve on the same page is straight, so this is the
drawing, not the scan): the turned crop is straightened on the baseline (deskew), so values are
read relative to the resting level; the exclusion boxes are on the straightened crop. See _ap.py."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_ap", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_ap.py"))
A = importlib.util.module_from_spec(_s)
_s.loader.exec_module(A)

SPEC = dict(
    rot90_cw=True,
    deskew=True,   # turned crop straightened on its longest line, the baseline
    XL=[1, 2, 3],
    YL=[0, 10, 20, 30, 40, 50, 60, 70, 80, 90, 100],
    cal=dict(x_side="above", y_side="right", tick=(25, 150), tick_w=24, xspan=(2200, 5960)),
    axis_margin=9,
    strip_line=dict(c0=1900, c1=5260, r_lo=110, r_hi=260, half=14),
    exclude=[(1670, 120, 1900, 385),      # 90 mV label
             (4640, 40, 4810, 300),       # a pen stroke on the calibration line
             (1800, 1450, 1895, 1565),    # 0
             (3085, 1450, 3175, 1565),    # 1
             (4345, 1450, 4435, 1565),    # 2
             (5600, 1435, 5850, 1600),    # 3 and the end of the trace
             (5555, 1540, 5960, 1680)],   # msec
    min_area=3000,
)


def read(image, at):
    # the top curve run until it crosses the baseline (0.82 msec), the lowest run after it
    return A.ranked(image, at, SPEC, [(0.02, 0.78, 1), (0.88, 3.0, -1)])
