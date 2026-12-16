"""Fig. 14 upper (p. 28, printed sideways): the computed membrane action potential, -V against t,
eqn. (26) for 15 mV initial depolarization at 18.5 degC. The crop is turned 90 deg clockwise so
that t runs to the right (_ap turn). On the turned crop: the -V scale bar on the left (ticks every
10 mV, labels 0, 50, 100, pointing right; 10 ... 100 matched); the time axis with marks 1 ... 4 msec
pointing up (the 0 mark lies under the initial step). The time labels, which sit on the positive
phase below the axis, are excluded and the positive phase is not read next to them. See _ap.py."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_ap", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_ap.py"))
A = importlib.util.module_from_spec(_s)
_s.loader.exec_module(A)

SPEC = dict(
    rot90_cw=True,
    XL=[1, 2, 3, 4],
    YL=[10, 20, 30, 40, 50, 60, 70, 80, 90, 100],   # the 0 tick is the bar's corner, not found as a tick
    cal=dict(x_side="above", y_side="right", tick=(25, 150), tick_w=24, xspan=(2150, 6160)),
    axis_margin=9,
    exclude=[(1790, 1425, 1900, 1550),    # 0
             (2830, 1425, 2920, 1550),    # 1
             (3845, 1425, 3945, 1550),    # 2
             (4855, 1435, 4980, 1565),    # 3
             (5890, 1435, 6000, 1565),    # 4
             (5790, 1555, 6160, 1620)],   # msec
    min_area=3000,
)


def read(image, at):
    # the top curve run up to where it crosses the axis (1.1 msec), the lowest run after it
    return A.ranked(image, at, SPEC, [(0.02, 1.08, 1), (1.15, 4.2, -1)])
