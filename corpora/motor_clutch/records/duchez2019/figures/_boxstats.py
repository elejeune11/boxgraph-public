"""Notched box plots (Figs. 4D, 8C, 8D, S4): the quartiles (box edges) and whisker ends of each box.

Found in the image, as for the medians (_boxes.py / read_boxes in _kit.py): the y axis is
calibrated on its ticks; a box is a group of columns holding coloured (saturated) pixels.
- Quartiles: the box's coloured fill ends at its top and bottom rows; the black outline lies
  just outside. Its thickness is measured at the box's quarter columns (clear of the notch); the
  edge is read at the outline's centre, with half its thickness + 1 px and the axis misfit as
  the interval.
- Whiskers: the dark vertical stem at the box's centre column is followed away from the box
  (through the outline) to its last dark row; the cap is the run of rows there where the dark
  ink is wider than the stem. The end is read at the cap's centre, with half the cap's
  thickness + 1 px and the axis misfit as the interval.
x is the box index left to right: 1 soft, 2 medium, 3 stiff (or 1 control, 2 CK-666).
`which` is one of q25, q75, whisker_lo, whisker_hi."""
import importlib.util
from pathlib import Path

import numpy as np


def _kit():
    spec = importlib.util.spec_from_file_location("duchez_kit", Path(__file__).with_name("_kit.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def read_stat(image, ylabels, n, which, sat=80, axis_frac=0.5):
    k = _kit()
    ax = k.y_axis(image, ylabels, frac=axis_frac)
    m = k.saturated_mask(image, sat)
    m[:, :ax.col1 + 3] = False
    m[:int(ax.top)] = False
    m[int(max(ax.all_ticks)) + 5:] = False
    groups = [(a, b) for a, b in k.runs(m.any(axis=0), gap=5) if b - a >= 30]
    if len(groups) != n:
        raise RuntimeError(f"found {len(groups)} boxes at {groups}, expected {n}")
    d = k.dark_mask(image, 110)
    out = []
    for xval, (a, b) in enumerate(groups, start=1):
        sub = m[:, a:b]
        rows = np.flatnonzero(sub.any(axis=1))
        rows = rows[rows < max(ax.all_ticks) + 5]
        top, bot = int(rows.min()), int(rows.max())
        cen = int(round((a + b) / 2))
        quarter = [int(a + 0.25 * (b - a)), int(a + 0.75 * (b - a))]
        if which in ("q25", "q75"):
            step = -1 if which == "q75" else 1
            edge = top if which == "q75" else bot
            thick = []
            for c in quarter:
                t = 0
                r = edge + step
                while 0 <= r < d.shape[0] and d[r, c] and t < 40:
                    t += 1
                    r += step
                thick.append(t)
            t = max(1, int(np.median(thick)))
            row = edge + step * (t + 1) / 2
            half = t / 2 + 1
            what = f"box edge (fill row {edge}), outline {t} px thick"
        else:
            step = -1 if which == "whisker_hi" else 1
            start = (top if step == -1 else bot) + step * 2
            # pass through the outline: begin where the stem is dark beyond it
            end = k._stem_end(k.dark_mask(image, 150), cen, start, step, gap=6)
            if end is None:
                out.append({"x": xval, "y": None, "note": "no whisker stem found"})
                continue
            # the cap: rows near the end where the dark ink around the stem is wider than the stem
            stem_w = []
            for r in range(int(start) + step * 10, int(start) + step * 40, step):
                rr = k.runs(d[r, cen - 60:cen + 61])
                if rr:
                    stem_w.append(max(e - s for s, e in rr))
            sw = float(np.median(stem_w)) if stem_w else 3.0
            cap = []
            r = end
            while abs(r - end) < 30:
                rr = k.runs(d[r, cen - 120:cen + 121])
                w = max((e - s for s, e in rr), default=0)
                if w > 3 * sw:
                    cap.append(r)
                elif cap:
                    break
                r -= step
            if cap:
                row = (min(cap) + max(cap)) / 2
                half = (max(cap) - min(cap) + 1) / 2 + 1
                what = f"whisker stem to row {end}, cap rows {min(cap)}-{max(cap)}"
            else:
                row = end
                half = 2.0
                what = f"whisker stem to row {end}, no cap found (end of the stem)"
        y = ax(row)
        unc = half * ax.per_px + ax.misfit_val
        out.append({"x": xval, "y": y, "lo": y - unc, "hi": y + unc, "px": [cen, row],
                    "px_lo": row + half, "px_hi": row - half,
                    "note": f"box columns {a}-{b}; {what}; axis misfit {ax.misfit_val:.4f}"})
    return out
