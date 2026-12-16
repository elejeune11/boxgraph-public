"""Fig. 13 upper (p. 27): the computed membrane action potential, -V against t, eqn. (26) for an
initial depolarization of 15 mV at 6 degC. y ticks 0 ... 100 mV point right from the y axis; x
ticks every 1 msec point up from the x axis (labels 0, 5, 10, 15, 20; all 21 ticks matched, the
unlabelled ones as the whole msec between). The scan is tilted ~0.4 deg and
is straightened first. The x labels below the axis are excluded (the curve's positive phase runs
through the label 10). See _ap.py."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_ap", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_ap.py"))
A = importlib.util.module_from_spec(_s)
_s.loader.exec_module(A)

SPEC = dict(
    XL=list(range(0, 21)),
    YL=[0, 10, 20, 30, 40, 50, 60, 70, 80, 90, 100],
    cal=dict(x_side="above", y_side="right", tick=(25, 120), tick_w=24, xspan=(1000, 4840)),
    deskew=True,
    axis_margin=9,   # the axis line is uneven in thickness; its edges otherwise read as curve
    exclude=[(1060, 1570, 1170, 1690),    # 0
             (1870, 1570, 1965, 1660),    # 5
             (2630, 1570, 2790, 1690),    # 10
             (3450, 1570, 3600, 1690),    # 15
             (4240, 1570, 4740, 1690)],   # 20 msec
    min_area=3000,
)


def read(image, at):
    return A.read(image, at, SPEC, pick="near", hint=10)
