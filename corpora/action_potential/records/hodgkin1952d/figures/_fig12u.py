"""Fig. 12, upper family (p. 26): computed membrane action potentials, -V against t, for initial
depolarizations of 90, 15, 7 and 6 mV at 6 degC (labels on the curves). y ticks 0 ... 110 mV
point right from the y axis; x ticks 1 ... 6 msec point up from the x axis (the 0 tick lies under
the initial step of the 90 mV curve). The curve labels and the x labels are excluded (the x label
boxes stop above the positive phase of the 15 mV curve, which runs just below them).

Each curve is read with _ap.ranked: in stretches of t where the curves keep their vertical order
(seen on the crop), the curve is the k-th run from the top (or the lowest). Positions where two
curves cross, or where the 7 and 6 mV curves run together (t < 1.5 msec), are not read."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_ap", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_ap.py"))
A = importlib.util.module_from_spec(_s)
_s.loader.exec_module(A)

SPEC = dict(
    XL=[1, 2, 3, 4, 5, 6],
    YL=[10, 20, 30, 40, 50, 60, 70, 80, 90, 100, 110],   # the 0 tick is the axis corner, not found as a tick
    cal=dict(x_side="above", y_side="right", tick=(20, 150), tick_w=24, xspan=(1200, 5100)),
    axis_margin=9,
    exclude=[(940, 300, 1100, 420),      # 90
             (1080, 1160, 1240, 1280),   # 15
             (2300, 1290, 2400, 1410),   # 7
             (2600, 1405, 2705, 1515),   # 6
             (780, 1615, 890, 1735),     # x label 0
             (1460, 1615, 1550, 1735),   # 1
             (2150, 1615, 2240, 1735),   # 2
             (2820, 1615, 2920, 1720),   # 3
             (3495, 1615, 3585, 1712),   # 4 (the positive phase runs just below)
             (4180, 1615, 4270, 1712),   # 5
             (4840, 1615, 4990, 1712),   # 6
             (4750, 1760, 5100, 1880)],  # msec
    min_area=3000,
)


def read(image, at, segments):
    return A.ranked(image, at, SPEC, segments)
