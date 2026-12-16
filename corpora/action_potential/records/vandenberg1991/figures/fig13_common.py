"""Fig. 13 (p. 17): state probabilities of the extended model during a pulse, one panel per
voltage. Only two of the seven curves are read: the open state O (the thick solid line) and
I_tot (dash-dot-dot), the topmost curve at the right edge of every panel.

Calibration from the image: the frame's left and right edges are t = 0 and 5 ms (labelled 0
and 5 under them), with the ticks hanging from the top edge at 1, 2, 3, 4 ms; the frame's
bottom and top edges are probability 0.0 and 1.0 (labelled), with the ticks pointing in from
the left edge at 0.2, 0.4, 0.6, 0.8.

O: the thick line is isolated by a morphological opening that removes every line thinner than
it (dotted and dashed curves, tick marks, text strokes thinner than the O line), then traced
by the smoothest path (trace_dp) leftwards from its run at the right edge of the frame.
I_tot: the thin-line image is traced by the smoothest path leftwards from the topmost run at the
right edge, bridging the gaps of the dash-dot-dot pattern.
"""
import importlib.util
import os

import numpy as np
from scipy import ndimage

from boxgraph import digitize as dg

_spec = importlib.util.spec_from_file_location("trace_dp", os.path.join(os.path.dirname(__file__), "trace_dp.py"))
tdp = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(tdp)


def mask(image):
    gray = image.astype(float).mean(axis=2)
    return gray < dg.dark_threshold(gray)


def block(idx):
    """The contiguous group of indices around the first one."""
    out = [idx[0]]
    for i in idx[1:]:
        if i == out[-1] + 1:
            out.append(i)
        else:
            break
    return out


def calibrate(m):
    H, W = m.shape
    colrun = np.array([dg._longest_run(m[:, c])[0] for c in range(W)])
    rowrun = np.array([dg._longest_run(m[r, :])[0] for r in range(H)])
    vc = np.nonzero(colrun >= 0.8 * colrun.max())[0]
    # top and bottom frame edges: the longest rows of the upper and of the lower half (the
    # bottom edge of a slightly tilted scan is broken into shorter runs)
    up, lo = rowrun[: H // 2], rowrun[H // 2:]
    hr_t = np.nonzero(up >= 0.8 * up.max())[0]
    hr_b = np.nonzero(lo >= 0.8 * lo.max())[0] + H // 2
    L = block(list(vc))
    R = block(list(vc[::-1]))
    T = block(list(hr_t))
    B = block(list(hr_b[::-1]))
    L, R, T, B = (min(L), max(L)), (min(R), max(R)), (min(T), max(T)), (min(B), max(B))
    # y ticks pointing right from the left frame edge
    ln = np.zeros(H, dtype=int)
    for r in range(T[1] + 5, B[0] - 5):
        n = 0
        while m[r, L[1] + 1 + n] and n < 80:
            n += 1
        ln[r] = n
    cand = [c for c, w in _groups((ln >= 12) & (ln <= 60)) if w <= 15]
    # curves leave the left edge too: keep the mark nearest each fifth of the frame height
    y0, y1 = (B[0] + B[1]) / 2.0, (T[0] + T[1]) / 2.0
    yt = _nearest(cand, [y0 + k * (y1 - y0) / 5.0 for k in (1, 2, 3, 4)], [0.2, 0.4, 0.6, 0.8], 20)
    yaxis = dg.Axis("linear", [(y0, 0.0)] + yt + [(y1, 1.0)])
    # x ticks hanging from the top frame edge
    dn = np.zeros(W, dtype=int)
    for c in range(L[1] + 5, R[0] - 5):
        n = 0
        while m[T[1] + 1 + n, c] and n < 80:
            n += 1
        dn[c] = n
    cand = [c for c, w in _groups((dn >= 12) & (dn <= 60)) if w <= 15]
    x0, x1 = (L[0] + L[1]) / 2.0, (R[0] + R[1]) / 2.0
    xt = _nearest(cand, [x0 + k * (x1 - x0) / 5.0 for k in (1, 2, 3, 4)], [1.0, 2.0, 3.0, 4.0], 20)
    xaxis = dg.Axis("linear", [(x0, 0.0)] + xt + [(x1, 5.0)])
    return L, R, T, B, xaxis, yaxis


def _nearest(cand, targets, values, tol):
    """(position, value) for each tick found near its expected place; a tick hidden under a
    label is left out (at least two must be found)."""
    out = []
    for t, v in zip(targets, values):
        near = [c for c in cand if abs(c - t) <= tol]
        if near:
            out.append((min(near, key=lambda c: abs(c - t)), v))
    if len(out) < 2:
        raise ValueError("fewer than two tick marks found")
    return out


def _groups(flags):
    out, start = [], None
    for i, f in enumerate(list(flags) + [False]):
        if f and start is None:
            start = i
        if not f and start is not None:
            out.append(((start + i - 1) / 2.0, i - start))
            start = None
    return out


def _interior(m, L, R, T, B, pad=4):
    out = np.zeros_like(m)
    out[T[1] + pad: B[0] - pad + 1, L[1] + pad: R[0] - pad + 1] = m[T[1] + pad: B[0] - pad + 1, L[1] + pad: R[0] - pad + 1]
    return out


def _read(path, at, xa, ya, thick, note, flip_w=None):
    cols = np.array(sorted(path))
    out = []
    for v in at:
        cx = xa.to_pixel(float(v))
        c = int(round(cx))
        if c in path:
            row, half = path[c]
            half = max(half, thick / 2.0) + 1.0
            how = "on the path"
        else:
            left, right = cols[cols < cx], cols[cols > cx]
            if len(left) == 0 or len(right) == 0 or right[0] - left[-1] > 60:
                out.append({"x": float(v), "y": None, "note": "not on the traced path"})
                continue
            cl, cr = left[-1], right[0]
            rl, rr = path[cl][0], path[cr][0]
            row = rl + (rr - rl) * (cx - cl) / (cr - cl)
            half = thick / 2.0 + 1.0 + abs(rr - rl) / 2.0
            how = f"in a gap of the line between columns {cl} and {cr}, interpolated"
        # local slope carries the x misfit into y
        ks = cols[np.abs(cols - cx) <= 30]
        slope = abs(np.polyfit(ks, [path[k][0] for k in ks], 1)[0]) if len(ks) > 5 else 0.0
        half += ya.residual_px + slope * xa.residual_px
        y = ya.to_value(row)
        out.append({"x": float(v), "y": y, "lo": ya.to_value(row + half), "hi": ya.to_value(row - half),
                    "px": [cx, row], "px_lo": row - half, "px_hi": row + half,
                    "note": f"{note}; {how}; misfits x {xa.residual_px:.1f} px, y {ya.residual_px:.1f} px"})
    return out


def _trace_leftwards(sub, seed_pick, max_gap, monotone=False):
    """Trace from the right edge leftwards: flip, trace left to right, flip back."""
    fl = sub[:, ::-1]
    W = sub.shape[1]
    c = 0
    while c < W and not fl[:, c].any():
        c += 1
    rs = tdp.runs(fl[:, c])
    s, e = seed_pick(rs)
    path = tdp.smooth_path(fl, c, W, (s + e - 1) / 2.0, max_gap=max_gap, monotone=monotone, skip_cost=0.3)
    return {W - 1 - k: v for k, v in path.items()}


def read_open(image, at):
    m = mask(image)
    L, R, T, B, xa, ya = calibrate(m)
    inner = _interior(m, L, R, T, B, pad=int(L[1] - L[0]) + 25)
    # thickness of thin lines: the frame edge width is that of the plotted thin lines' scale;
    # O is drawn about twice as thick: open with a square of the frame width + 2
    k = int(L[1] - L[0] + 1) + 2
    thick_only = ndimage.binary_opening(inner, structure=np.ones((k, k)))
    path = _trace_leftwards(thick_only, lambda rs: rs[-1], max_gap=40)
    # the run heights in the opened image understate the line; widen by the opening size
    path = {c: (r, h + k / 2.0) for c, (r, h) in path.items()}
    return _read(path, at, xa, ya, k + 2, f"thick solid line O isolated by an opening of {k} px")


def read_itot(image, at):
    m = mask(image)
    L, R, T, B, xa, ya = calibrate(m)
    inner = _interior(m, L, R, T, B, pad=int(L[1] - L[0]) + 25)
    thick = float(L[1] - L[0] + 1)
    path = _trace_leftwards(inner, lambda rs: rs[0], max_gap=45)
    return _read(path, at, xa, ya, thick + 2, "dash-dot-dot line I_tot, traced from the topmost run at the right edge")
