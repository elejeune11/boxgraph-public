"""Fig. 19, lower panel (p. 33): computed g_K (left scale, m.mho/cm2) and h (right scale)
against t during the membrane action potential at 6 degC (15 mV initial depolarization). The x
axis has time marks every 1 msec pointing up (labels 0, 5, 10, 15, 20 msec). The left scale has
ticks every 1 m.mho/cm2 pointing right (labels 0, 5, 10); the right scale ticks every 0.1 pointing
left (labels 0 ... 0.6). The dashed line at h = 0.6 is made of short dashes, which the area
threshold drops; the curve labels h and g_K and the unit label are excluded.

The two curves cross near 1.5 and 4.8 msec: g_K (rising from 0 to its peak near 2.7 msec) is
the lower curve before 1.35 msec and after 5.1 msec and the upper between 1.7 and 4.5 msec; h
(falling from 0.6) the other way round, as seen on the crop."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_ap", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_ap.py"))
A = importlib.util.module_from_spec(_s)
_s.loader.exec_module(A)

_common = dict(
    deskew=True,
    # the time marks run to 23 msec (the right scale stands at ~24); the 19 msec mark is not found
    XL=list(range(0, 19)) + [20, 21, 22, 23],
    axis_margin=9,
    exclude=[(0, 0, 1100, 150),          # m.mho/cm2
             (0, 0, 330, 1504),          # the left scale (for the h reading, which keeps it)
             (1600, 480, 1730, 640),     # h
             (1675, 865, 1850, 1060)],   # g_K
    min_area=9000,   # above the area of one dash of the resting line at 1600 dpi
)

# g_K ticks every 1 m.mho/cm2 up to 14 (labels 0, 5, 10); the 0 tick merges with the axis and the
# 12 tick is not found, so 1 ... 11, 13, 14 are matched
SPEC_GK = dict(_common, YL=list(range(1, 12)) + [13, 14],
               cal=dict(x_side="above", y_side="right", tick=(60, 220), tick_w=30, xrow_hint=1305,
                        xspan=(380, 5240)))
SPEC_H = dict(_common, YL=[0.1, 0.2, 0.3, 0.4, 0.5, 0.6],
              cal=dict(x_side="above", y_side="left", y_from_right=True, tick=(60, 220), tick_w=30,
                       xrow_hint=1305, xspan=(380, 5240)))
