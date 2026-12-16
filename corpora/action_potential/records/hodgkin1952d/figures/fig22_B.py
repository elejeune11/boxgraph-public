"""Fig. 22 B (p. 38): tracing of an anode-break response of a giant axon (long electrode) at
18.5 degC after the sudden end of a current that had raised the membrane potential by 26.5 mV,
-V against t. y ticks -30 ... 50 mV point right from the y axis (those above the x axis are
matched, 0 on the axis); time marks every 1 msec point up from the x axis (labels 0 ... 8 msec).
The spike rises above the panel into panel A: the crop starts above its peak and panel A's lines
on both sides of the spike are excluded by boxes (found by eye), as are the labels. See _ap.py."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_ap", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_ap.py"))
A = importlib.util.module_from_spec(_s)
_s.loader.exec_module(A)

SPEC = dict(
    deskew=True,   # the x axis is tilted slightly; the crop is straightened on it first
    XL=list(range(0, 9)),
    YL=[0, 10, 20, 30, 40, 50],
    cal=dict(x_side="above", y_side="right", tick=(20, 90), tick_w=20, frac=0.4, xspan=(700, 3900),
             yspan=(800, 1890), y_zero_on_axis=True),   # yspan: below panel A's own y ticks
    axis_margin=9,
    exclude=[(0, 0, 1582, 730),       # panel A left of the B spike
             (1698, 0, 4508, 730),    # panel A right of the B spike
             (877, 1208, 1025, 1368),   # B (boxes padded ~25 px for the straightening)
             (771, 1677, 885, 1842),    # 0
             (1525, 1677, 1649, 1851),  # 2
             (2252, 1686, 2371, 1851),  # 4
             (2979, 1686, 3098, 1851),  # 6
             (3687, 1686, 4188, 1865)], # 8 msec
    min_area=3000,
)


def read(image, at):
    # the only curve of the panel: the top curve run in each column
    return A.ranked(image, at, SPEC, [(0.02, 10, 1)])
