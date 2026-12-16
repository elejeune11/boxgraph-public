"""Fig. 22 A (p. 38): the computed anode-break response, -V against t, eqn. (26) from -V = -30 mV
held for t < 0, at 6 degC. y ticks -30 ... 100 mV point right from the y axis; the x axis is the
0 mV line, with time marks every 1 msec pointing up (labels 0, 10, 20, 30 msec). The spike of
panel B (a separate tracing below) rises into this panel across the x axis near t = 8 msec and is
excluded by a box (found by eye on the crop), as are the x labels and the panel letter. See _ap.py."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_ap", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_ap.py"))
A = importlib.util.module_from_spec(_s)
_s.loader.exec_module(A)

SPEC = dict(
    # time marks 0 ... 34 msec; those at 26-28 msec run into the curve, which lies on the axis
    # there, and are not found as ticks
    XL=list(range(0, 26)) + list(range(29, 35)),
    # y ticks are searched above the x axis only: 0 (on the axis), 10 ... 90 and the unlabelled
    # top mark at 110 (the 100 mark is not found as a tick)
    YL=[0, 10, 20, 30, 40, 50, 60, 70, 80, 90, 110],
    cal=dict(x_side="above", y_side="right", tick=(20, 90), tick_w=20, xrow_hint=2210, frac=0.4, xspan=(800, 4312),
             y_zero_on_axis=True),
    axis_margin=9,
    exclude=[(1590, 2235, 1700, 2900),   # the spike of panel B, below the axis
             (885, 1125, 1025, 1295),    # A
             (795, 1985, 885, 2140),     # 0
             (1715, 1985, 1895, 2140),   # 10
             (2660, 1985, 2840, 2140),   # 20
             (2455, 1995, 2525, 2085),   # a stray mark near 17 msec
             (3600, 1985, 4130, 2140)],  # 30 msec
    min_area=3000,
)


def read(image, at):
    # the only curve of the panel: the top curve run in each column
    return A.ranked(image, at, SPEC, [(0.1, 30, 1)])
