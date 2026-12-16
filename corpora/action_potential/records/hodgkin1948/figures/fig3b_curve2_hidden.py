"""Text-fig. 3b, curve 2: the filled dot(s) that fig3b_curve2 misses because the dot, the open
circle of curve 1 beside it and the drawn lines merge into one blob too large for its marker test
(near 20 ms). Calibration and markers as in _fig3.py, panel settings as in fig3b_curve2.py.

For each open circle of curve 1 with no filled dot read within 80 px, the dark mask is opened by a
disk wider than a drawn line (lines vanish, dots stay), the open circle's disk plus its ring is
cut out, and what is left near it is the visible part of a hidden dot. A circle of the clean dots'
diameter is fitted (robustly) to that part's outer edge, away from the cut; the fit misfit and the
fraction of the edge seen widen the interval. No error bars are drawn."""
import importlib.util
import math
import os

import numpy as np
from scipy import ndimage

_here = os.path.dirname(os.path.abspath(__file__))


def _load(name):
    s = importlib.util.spec_from_file_location(name, os.path.join(_here, name + ".py"))
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


_m = _load("_fig3")
PANEL = _load("fig3b_curve2").PANEL


def _disk(sz):
    yy, xx = np.mgrid[-sz // 2 + 1:sz // 2 + 1, -sz // 2 + 1:sz // 2 + 1]
    return xx ** 2 + yy ** 2 <= (sz // 2) ** 2


def read(image, at):
    P = _m.Panel(image, **PANEL)
    circles = P.open_circles()
    dots = P.filled_dots()
    clean = [2 * r for _, _, r, _, ex in dots if not ex]
    D = float(np.median(clean)) if clean else 55.0
    interior = P.interior()
    H, W = interior.shape
    half = int(2.2 * D)
    found = []
    for cx, cy, R, _, _ in circles:
        if any(math.hypot(cx - a, cy - b) < 80 for a, b, *_ in dots):
            continue
        # a window around the circle, padded so the opening is not cut at its edges
        c0, c1 = max(int(cx) - half - 40, 0), min(int(cx) + half + 40, W)
        r0w, r1w = max(int(cy) - half - 40, 0), min(int(cy) + half + 40, H)
        op = ndimage.binary_opening(interior[r0w:r1w, c0:c1], structure=_disk(31))
        yy, xx = np.mgrid[r0w:r1w, c0:c1]
        box = (np.abs(xx - cx) < half) & (np.abs(yy - cy) < half)
        dist = np.hypot(xx - cx, yy - cy)
        part = op & box & (dist >= R + 14)  # cut out the circle and its ring
        lab, n = ndimage.label(part)
        cands = []
        for i in range(1, n + 1):
            reg = lab == i
            if reg.sum() < 0.35 * math.pi * (D / 2) ** 2:
                continue
            edge = reg & ~ndimage.binary_erosion(reg)
            # the outer edge only: drop pixels on the cut around the open circle
            edge &= dist > R + 17
            ys, xs = np.nonzero(edge)
            if len(xs) < 30:
                continue
            ys, xs = ys + r0w, xs + c0
            r0 = D / 2
            ex, ey = xs.mean(), ys.mean()
            keep = np.ones(len(xs), bool)
            for _ in range(30):
                dx, dy = xs[keep] - ex, ys[keep] - ey
                rr = np.hypot(dx, dy) + 1e-9
                res = rr - r0
                ex += float(np.mean(res * dx / rr))
                ey += float(np.mean(res * dy / rr))
                allres = np.abs(np.hypot(xs - ex, ys - ey) - r0)
                keep = allres < max(3.0, 2.5 * float(np.median(allres)))
            rms = float(np.sqrt(np.mean((np.hypot(xs[keep] - ex, ys[keep] - ey) - r0) ** 2)))
            frac = min(keep.sum() / (2 * math.pi * r0), 1.0)
            if rms > 4.0 or frac < 0.25:
                continue
            # a hidden dot touches the circle; one already read elsewhere is not read again
            if math.hypot(ex - cx, ey - cy) > R + r0 + 10:
                continue
            if any(math.hypot(ex - a, ey - b) < D for a, b, *_ in dots):
                continue
            err = 3.0 + 2 * rms + (1 - frac) * 0.25 * D
            cands.append((rms, float(ex), float(ey), r0, err,
                          f"merged with the open circle at {P.to_val(cx, cy)[0]:.1f} ms and the lines: "
                          f"circle of the clean dots' diameter ({D:.0f} px) fitted to {100 * frac:.0f} % "
                          f"of its outer edge, rms {rms:.1f} px"))
        if cands:  # one dot per circle: the best-fitting part
            found.append(min(cands)[1:])
    return P.read_markers(sorted(found), "filled dot (curve 2), hidden")
