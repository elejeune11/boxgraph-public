"""Fig. 2D (PDF p. 3): maximal force per pillar of individual 3T3 fibroblasts on ellipsoidal
(anisotropic) pillars: the filled triangles, with their error bars. The open circles (cylindrical
pillars) are read in fig2d_max_fib_cyl.py.

The axes are calibrated by `calibrate` in the shared code _kit.py (tick marks found in the image,
matched in order to the printed labels x: 0-200, y: 0-80; the misfit is the largest tick residual).

Triangles: the black ink inside the frame is opened with a 16 px square, which removes the
error-bar stems and caps, the fitted line and the outlines of the open circles (all thinner) and
keeps filled markers. A kept component of triangle size (20-70 px on each side) whose top quarter
is much narrower than its bottom quarter (apex up) is a triangle. A larger component (the clump of
overlapping markers at the soft end) cannot be separated and is not read.

Centre: plotting programs centre a triangle symbol either on its box or on its centroid (two
thirds of the way down from the apex); y is taken halfway between the two, with an interval
covering both, plus 2 px and the y misfit.

Error bars: the bitmap behind this figure is coarse (about 300 dpi), so a stem is faint and can
break for a few rows next to the marker. Along the triangle's centre column (+-4 px), from the
apex upwards and from the base downwards, ink is followed while gaps stay below 12 px. The cap is
the group of rows at the far end where the ink is at least 70% of the widest row there; its centre
row is the bar end, +-(half the cap's thickness + 2 px + misfit). If no ink leaves the marker, the
bar is reported as at most the marker.
"""
import importlib.util
from pathlib import Path

import numpy as np
from scipy import ndimage as ndi

KIT = Path(__file__).with_name("_kit.py")
CONFIG = {"xlabels": [0, 50, 100, 150, 200], "ylabels": [0, 20, 40, 60, 80]}
OPEN_PX = 16
SIZE = (20, 70)
LETTER = [340, 120, 480, 270]   # the panel letter "D", in crop pixels (c0, r0, c1, r1)


def _kit():
    spec = importlib.util.spec_from_file_location("ghibaudo2008_kit_tri", KIT)
    kit = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(kit)
    return kit


def _width(row, cx):
    """Width of the ink run through (or nearest to) column cx in this row, within +-30 px."""
    lo, hi = max(cx - 30, 0), min(cx + 31, len(row))
    cols = np.flatnonzero(row[lo:hi]) + lo
    return int(cols.max() - cols.min() + 1) if len(cols) else 0


def _bar(d, cx, start, step, stop):
    """Follow ink along column cx (+-4 px) from row `start`; return (cap centre row, half
    thickness) or None when no ink leaves the marker."""
    c0, c1 = cx - 4, cx + 5
    r, gap, rows = start, 0, []
    while (r - stop) * step < 0:
        if d[r, c0:c1].any():
            rows.append(r)
            gap = 0
        else:
            gap += 1
            if gap >= 12:
                break
        r += step
    if len(rows) < 4:
        return None
    # the last 30 px of the walk hold the cap
    far = rows[-1]
    seg = [q for q in rows if abs(q - far) <= 30]
    w = {q: _width(d[q], cx) for q in seg}
    wmax = max(w.values())
    cap = sorted(q for q in seg if w[q] >= 0.7 * wmax)
    # the group of cap rows farthest out
    groups, cur = [], [cap[0]]
    for q in cap[1:]:
        if q - cur[-1] <= 2:
            cur.append(q)
        else:
            groups.append(cur)
            cur = [q]
    groups.append(cur)
    g = groups[0] if step < 0 else groups[-1]
    return (g[0] + g[-1]) / 2.0, (g[-1] - g[0] + 1) / 2.0


def read(image, at):
    kit = _kit()
    d, xa, ya, box, f = kit.calibrate(image, CONFIG)
    c0, r0, c1, r1 = box
    inner = np.zeros_like(d)
    inner[r0 + 6:r1 - 6, c0 + 6:c1 - 6] = d[r0 + 6:r1 - 6, c0 + 6:c1 - 6]
    op = ndi.binary_opening(inner, structure=np.ones((OPEN_PX, OPEN_PX), bool))
    lab, _ = ndi.label(op)
    out = []
    for i, sl in enumerate(ndi.find_objects(lab), start=1):
        top, bot = sl[0].start, sl[0].stop - 1
        left, right = sl[1].start, sl[1].stop - 1
        if LETTER[0] <= left and right <= LETTER[2] and LETTER[1] <= top and bot <= LETTER[3]:
            continue
        h, w = bot - top + 1, right - left + 1
        if not (SIZE[0] <= h <= SIZE[1] and SIZE[0] <= w <= SIZE[1]):
            continue
        # the triangle itself, in the unopened ink: the component's rows and columns
        m = lab[sl] == i
        q = max(h // 4, 1)
        wt = m[:q].sum(axis=1).mean()
        wb = m[-q:].sum(axis=1).mean()
        if not wt < 0.6 * wb:
            continue   # not a triangle with its apex up
        cx = (left + right) / 2.0
        icx = int(round(cx))
        y_box = (top + bot) / 2.0
        y_cen = top + 2.0 * h / 3.0
        cy = (y_box + y_cen) / 2.0
        half = abs(y_cen - y_box) / 2.0 + 2 + ya.misfit
        y = ya.v(cy)
        dy = half * ya.per_px()
        dx = (2 + xa.misfit) * xa.per_px()
        rec = {"x": xa.v(cx), "y": y, "lo": y - dy, "hi": y + dy, "px": [cx, cy],
               "note": f"triangle {w}x{h} px (opened); centre between box and centroid; x +-{dx:.3g}"}
        up = _bar(d, icx, top - 1, -1, r0)
        dn = _bar(d, icx, bot + 1, 1, r1)
        if up is None or dn is None:
            rec["note"] += "; error bar not found outside the marker"
        else:
            (ur, uh), (lr, lh) = up, dn
            rec["bar_hi"] = ya.v(ur)
            rec["bar_lo"] = ya.v(lr)
            rec["bar_hi_outer"] = ya.v(ur - (uh + 2 + ya.misfit))
            rec["bar_lo_outer"] = ya.v(lr + (lh + 2 + ya.misfit))
            rec["px_lo"] = ur
            rec["px_hi"] = lr
            rec["note"] += (f"; caps at rows {ur:.0f} and {lr:.0f}, midpoint {ya.v((ur + lr) / 2):.3g} nN"
                            " (a check on the centre)")
        out.append(rec)
    out.sort(key=lambda r: r["x"])
    return out
