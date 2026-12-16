"""Fig. 5 (p. 8): membrane current 200 us after steps, against Vm during the step, in high K+.

Calibration (see _cal.py): y axis found in columns 190-250, x axis in rows 1955-1995 of the
600 dpi crop. y ticks, top to bottom, are the printed 1.2, 0.8, 0.4, 0 (the zero line), 0.4,
0.8, 1.2, 1.6, the lower four inward (negative: the axis is labelled OUT above zero and IN
below, with the magnitudes printed unsigned); the ninth tick-like run (the x axis itself) is
dropped. x ticks are the printed -120 ... 120 every 40 mV (the first two runs found are the
y axis itself and are dropped). Misfits about 1.6 px in y and 1.1 px in x.

Markers: filled circles (TEA, 100 mM K+, leak subtracted), filled triangles (TEA, 440 mM K+,
leak subtracted), open circles (no TEA, 100 mM K+, B47), open triangles (no TEA, 440 mM K+,
B39), '+' (TEA, 100 mM K+, before leak subtraction) and 'x' (TEA, 440 mM K+, before leak
subtraction). Sizes measured on the image (px at 600 dpi). The legend and the OUT/IN arrow
labels are excluded. Thresholds per kind are set between the true markers (scores 0.6-0.95)
and the line crossings and letters (below 0.6), checked on the overlay.
"""
import importlib.util
import os

import numpy as np

_s = importlib.util.spec_from_file_location("_cal", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_cal.py"))
C = importlib.util.module_from_spec(_s)
_s.loader.exec_module(C)

KINDS = {"disk": ("disk", 31, 3), "tri": ("tri", 36, 3), "ring": ("ring", 31, 6),
         "otri": ("otri", 34, 6), "plus": ("plus", 32, 7), "cross": ("cross", 30, 8)}
# (threshold, margin over the other kinds)
THR = {"disk": (0.6, 0.0), "tri": (0.55, 0.0), "ring": (0.6, 0.0), "otri": (0.6, 0.0),
       "plus": (0.62, 0.0), "cross": (0.6, 0.4)}
EXCLUDE = [(1180, 1420, 1840, 1960),   # legend
           (320, 600, 520, 940),       # OUT / IN labels and arrows
           (0, 0, 300, 2060)]          # y axis and its ticks (no data left of Vm = -125 mV)


def panel(image):
    return C.Panel(image, (190, 250), (1955, 1995), [1.2, 0.8, 0.4, 0, -0.4, -0.8, -1.2, -1.6],
                   [-120, -80, -40, 0, 40, 80, 120], max_len=400, ypick=range(8), xpick=range(2, 9))


def all_series(image):
    P = panel(image)
    out = {}
    for k in KINDS:
        thr, margin = THR[k]
        pts = C.markers(P, KINDS, k, thr, exclude=EXCLUDE, margin=margin)
        out[k] = pts
    # a filled-triangle maximum on an 'x' (the two overlap at Vm near -76 mV, I near -1.2):
    # where a 'x' maximum lies within 6 px of a filled-triangle maximum, the mark is an 'x'
    out["tri"] = [p for p in out["tri"] if all(np.hypot(p[0] - q[0], p[1] - q[1]) > 8 for q in out["cross"])]
    return P, out


def read_kind(image, kind, note):
    P, S = all_series(image)
    pts = sorted(S[kind], key=lambda p: P.X(p[0], p[1]))
    size = KINDS[kind][1]
    others = [q for k, v in S.items() if k != kind for q in v]
    overlap = {i for i, p in enumerate(pts) if any(np.hypot(p[0] - q[0], p[1] - q[1]) < size for q in others)}
    return C.readings(P, pts, size, note, overlap)
