"""Fig. 9 (p. 13): first latency histograms (hatched bars, SD error bars), three panels stacked
in one frame: -28 mV (top), -38 mV, -48 mV (bottom). The crop holds the whole figure, so that
each panel is calibrated with the shared time axis.

Calibration from the image: the frame's left and right edges are t = 0 and 10 ms (labelled 0
and 10 under them); the ticks along the bottom edge at 2, 4, 6, 8 ms refine it. The panels'
baselines are the long horizontal lines inside the frame (labelled 0.00); the y ticks pointing
in from the left frame edge above each baseline are 0.05 apart (labelled 0.05, 0.10, 0.15).
Bars and error bars: hatched_common.
"""
import importlib.util
import os

import numpy as np

from boxgraph import digitize as dg

_spec = importlib.util.spec_from_file_location("hatched_common", os.path.join(os.path.dirname(__file__), "hatched_common.py"))
h = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(h)


def _block(idx):
    out = [idx[0]]
    for i in idx[1:]:
        if i == out[-1] + 1:
            out.append(i)
        else:
            break
    return out


def layout(m):
    H, W = m.shape
    colrun = np.array([dg._longest_run(m[:, c])[0] for c in range(W)])
    # the left frame edge is fainter and broken in the scan: frame edges are the outermost
    # columns with a run of at least half the longest
    vc = np.nonzero(colrun >= 0.5 * colrun.max())[0]
    L, R = _block(list(vc)), _block(list(vc[::-1]))
    L, R = (min(L), max(L)), (min(R), max(R))
    span = R[0] - L[1]
    rowrun = np.array([dg._longest_run(m[r, L[0]:R[1] + 1])[0] for r in range(H)])
    long_rows = np.nonzero(rowrun >= 0.7 * span)[0]
    lines = [(int(c - w / 2 + 0.5), int(c + w / 2 - 0.5)) for c, w in h.groups(np.isin(np.arange(H), long_rows))]
    return L, R, lines


def x_axis(m, L, R, bottom):
    W = m.shape[1]
    up = np.zeros(W, dtype=int)
    for c in range(L[1] + 5, R[0] - 5):
        n = 0
        while m[bottom[0] - 1 - n, c] and n < 60:
            n += 1
        up[c] = n
    cand = [c for c, w in h.groups((up >= 10) & (up <= 50)) if w <= 12]
    x0, x1 = (L[0] + L[1]) / 2.0, (R[0] + R[1]) / 2.0
    marks = [(x0, 0.0), (x1, 10.0)]
    for k, v in zip((1, 2, 3, 4), (2.0, 4.0, 6.0, 8.0)):
        t = x0 + k * (x1 - x0) / 5.0
        near = [c for c in cand if abs(c - t) <= 20]
        if near:
            marks.append((min(near, key=lambda c: abs(c - t)), v))
    return dg.Axis("linear", marks)


def _inward(m, rows, start, step):
    flags = np.zeros(m.shape[0], dtype=bool)
    for r in rows:
        n = 0
        while m[r, start + step * n] and n < 80:
            n += 1
        flags[r] = 15 <= n <= 70
    return [c for c, w in h.groups(flags) if w <= 12]


def y_axis(m, L, R, base, top):
    # ticks point in from both frame edges; a bar's top line can touch one edge, so only marks
    # found on both edges (within 5 px) are taken
    rows = range(top + 10, base[0] - 10)
    left = _inward(m, rows, L[1] + 1, 1)
    right = _inward(m, rows, R[0] - 1, -1)
    zero = (base[0] + base[1]) / 2.0
    both = sorted([(a + min(right, key=lambda b: abs(b - a))) / 2.0 for a in left
                   if right and min(abs(b - a) for b in right) <= 5], reverse=True)
    if len(both) >= 2:
        cand = both
    else:
        # a label can cover the ticks on one edge: take the marks of either edge that fall on
        # the most regular grid counted up from the baseline
        cand = sorted(set(left) | set(right), reverse=True)
    arr = np.array(cand)
    best, best_s = -1, None
    for s10 in range(1000, 8000):
        s = s10 / 10.0
        k = np.round((zero - arr) / s)
        sc = int(np.sum((k >= 1) & (np.abs(zero - k * s - arr) <= 4)))
        if sc > best or (sc == best and s > best_s):
            best, best_s = sc, s
    marks = [(zero, 0.0)]
    for t in cand:
        k = round((zero - t) / best_s)
        if k >= 1 and abs(zero - k * best_s - t) <= 4:
            marks.append((t, k * 0.05))
    return dg.Axis("linear", marks)


def read_panel(image, index):
    m, fill = h.masks(image)
    L, R, lines = layout(m)
    # lines from the top: frame top, baseline -28, baseline -38, baseline -48 (= frame bottom)
    if len(lines) != 4:
        raise ValueError(f"expected 4 long horizontal lines (frame top and three baselines), found {len(lines)}")
    top, base = lines[index][1], lines[index + 1]
    xa = x_axis(m, L, R, lines[3])
    ya = y_axis(m, L, R, base, top)
    return h.read_panel(m, fill, base[0], top + 5, (L[0] + L[1]) / 2.0, (R[0] + R[1]) / 2.0, xa, ya, True)
