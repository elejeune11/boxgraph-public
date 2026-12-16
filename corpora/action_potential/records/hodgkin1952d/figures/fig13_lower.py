"""Fig. 13 lower (p. 27): tracing of a membrane action potential recorded at 9.1 degC (axon 14),
-V against t. y ticks 0 ... 100 mV point right from the scale bar on the left; time marks every
1 msec point up from the baseline (labels 0, 5, 10, 15). The '100 mV' calibration line across the
top is excluded, as are the time labels below the baseline. The tracing is curved (the caption
says so): the baseline sinks by ~30 px (~2 mV) over the first 10 msec and is not straightened;
values are read against the scale bar as drawn. See _ap.py."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_ap", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_ap.py"))
A = importlib.util.module_from_spec(_s)
_s.loader.exec_module(A)

SPEC = dict(
    XL=[1] + list(range(3, 16)),   # the 2 msec mark is hidden where the falling phase crosses it
    YL=[0, 20, 30, 40, 50, 60, 70, 80, 90, 100],   # the 10 mV tick is too short to pass the length test
    cal=dict(x_side="above", y_side="right", tick=(25, 120), tick_w=24, xspan=(1250, 4500),
             frac=0.3, xrow_hint=1465),
    axis_margin=9,
    exclude=[(1000, 0, 3700, 158),       # 100 mV calibration line (left and middle)
             (3700, 0, 4880, 210),       # its right end, lower
             (1050, 1500, 1200, 1700),   # 0
             (2150, 1500, 2280, 1700),   # 5
             (3200, 1500, 3400, 1700),   # 10
             (4300, 1500, 4880, 1700)],  # 15 msec and the trace ends
    min_area=3000,
)


def read(image, at):
    # the top curve run during the spike, the lowest run (the positive phase) after it
    return A.ranked(image, at, SPEC, [(0.2, 1.9, 1), (2.1, 13, -1)])
