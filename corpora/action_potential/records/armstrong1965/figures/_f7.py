"""Fig. 7 (p. 11): steady-state gm against Vm for fibers in 100 mM K+ after a conditioning
hyperpolarization.

Calibration (see _cal.py): y axis found in columns 220-270, x axis in rows 1915-1950 of the
600 dpi crop. y ticks, top to bottom, are 12, 11, ..., 1, 0 (labels printed every 2; the
unlabelled ticks between them are the odd values; the 0 tick is the x axis itself). x ticks are
the printed -100 (the y axis itself), -80, -60, -40, -20, 0. Misfits under 2 px.

Markers (caption): open triangles axon B41 (100 mM K+ and choline, no TEA), open circles B39
(no TEA), filled circles B40 (TEA), filled triangles B44 (TEA). Sizes measured on the image (px
at 600 dpi). The legend at the top left is excluded.
"""
import importlib.util
import os

import numpy as np

_s = importlib.util.spec_from_file_location("_cal", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_cal.py"))
C = importlib.util.module_from_spec(_s)
_s.loader.exec_module(C)

KINDS = {"disk": ("disk", 32, 3), "tri": ("tri", 44, 3), "ring": ("ring", 32, 7), "otri": ("otri", 44, 8)}
THR = {"disk": (0.6, 0.0), "tri": (0.62, 0.0), "ring": (0.6, 0.0), "otri": (0.6, 0.0)}
NEAR = 12    # px: a maximum is dropped if another kind scores higher this close (triangle centroids sit low)
EXCLUDE = [(300, 150, 900, 420),     # legend
           (0, 0, 290, 2150),        # y axis and its ticks
           (0, 1895, 1780, 2150)]    # x axis ticks (no data below gm = 0.25)


def panel(image):
    return C.Panel(image, (220, 270), (1915, 1950), list(range(12, -1, -1)),
                   [-100, -80, -60, -40, -20, 0], max_len=3000)


def all_series(image):
    P = panel(image)
    out = {}
    for k in KINDS:
        thr, margin = THR[k]
        out[k] = C.markers(P, KINDS, k, thr, exclude=EXCLUDE, margin=margin, near=NEAR)
    return P, out


def read_kind(image, kind, note):
    P, S = all_series(image)
    pts = sorted(S[kind], key=lambda p: P.X(p[0], p[1]))
    size = KINDS[kind][1]
    others = [q for k, v in S.items() if k != kind for q in v]
    overlap = {i for i, p in enumerate(pts) if any(np.hypot(p[0] - q[0], p[1] - q[1]) < size for q in others)}
    return C.readings(P, pts, size, note, overlap)
