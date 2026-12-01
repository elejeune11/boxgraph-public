"""Reading code for Supplementary Fig. 2j: coloured markers with error bars of the same colour, one per category
tick (red squares 'After', blue circles 'Before'; the blue series is drawn over the red one).

Everything is read from the image: the y axis and its ticks (fitted to the printed labels by _dotplot.YAxis), the
category ticks under the x axis (_dotplot.x_ticks), and for each category, in a window around its tick:
- the marker: the rows where the series' colour is at least 60 % as wide as its widest row (the marker is wider
  than its error bar's stem and caps); its centre row is the value, read to a quarter of the marker's height;
- the error bar: the top-most and bottom-most rows of the series' colour in the stem's column band; where those
  ends lie within the other series' error bar drawn on top, the end is hidden and is not read.
"""
import importlib.util
import os

import numpy as np

_spec = importlib.util.spec_from_file_location(
    "barcelona2024_figures_dotplot", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_dotplot.py"))
D = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(D)


def masks(image):
    a = image[..., :3].astype(int)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    # strict (pure marker colour) for markers; by dominance of one channel for error bars, so that thin blurred
    # lines (e.g. a red cap at (175, 73, 114)) still count
    return {"blue": (b > 150) & (r < 110) & (g < 110), "red": (r > 170) & (g < 110) & (b < 110),
            "blue_line": (b > 140) & (b - np.maximum(r, g) > 50), "red_line": (r > 140) & (r - np.maximum(g, b) > 50)}


def read_series(image, at, ylabels, series, n_ticks, over=None):
    blk = D.black_mask(image)
    ax = D.YAxis(blk, ylabels)
    th = ax.line
    ticks, r_axis = D.x_ticks(blk, ax, n_ticks)
    T = float(np.median(np.diff(ticks)))
    m = masks(image)
    mk = m[series]
    top_mask = m[over] if over else None
    out = []
    for x in at:
        g = int(round(x))
        c = int(round(ticks[g - 1]))
        c0, c1 = max(c - int(0.3 * T), 0), c + int(0.3 * T)
        win = mk[:r_axis, c0:c1]
        widths = win.sum(axis=1)
        if widths.max() == 0:
            out.append({"x": x, "y": None, "note": f"no {series} pixels at this category"
                        + (f" (marker and bar hidden under the {over} ones)" if over else "")})
            continue
        # the marker: the tallest run of rows wider than a stem (caps are as wide but only a line thick)
        runs = D._runs(widths >= 2 * th)
        if not runs:
            out.append({"x": x, "y": None, "note": f"no {series} marker visible at this category"})
            continue
        a_, b_ = max(runs, key=lambda ab: ab[1] - ab[0])
        rows = np.arange(a_, b_ + 1)
        cy = (a_ + b_) / 2
        h = b_ - a_ + 1
        cols = np.where(win[a_:b_ + 1].any(axis=0))[0]
        cx = c0 + (cols.min() + cols.max()) / 2
        y = ax.val(cy)
        lo, hi = ax.val(cy + max(h / 4, 2)) - ax.misfit, ax.val(cy - max(h / 4, 2)) + ax.misfit
        rec = {"x": x, "y": y, "lo": lo, "hi": hi, "px": [float(cx), float(cy)],
               "px_lo": float(cy - max(h / 4, 2)), "px_hi": float(cy + max(h / 4, 2)),
               "note": f"{series} marker centre (marker {h} px high)"}
        if h < 0.5 * widths.max() or len(rows) == 0:
            rec["note"] += "; marker partly hidden"
        # the error bar: the series' colour in a band as wide as the marker around the stem, above and below the
        # marker; an end is read where its cap shows (a row of the colour at least two line widths wide)
        half = max(int((cols.max() - cols.min()) / 2), th)
        band = m[series + "_line"][:r_axis, int(cx) - half:int(cx) + half + 1]
        bw = band.sum(axis=1)
        notes = []
        ends = {}
        above = [r for r in range(0, a_) if bw[r] > 0]
        below = [r for r in range(b_ + 1, r_axis) if bw[r] > 0]
        for name, rs in (("upper", above), ("lower", below)):
            rr = (min(rs) if name == "upper" else max(rs)) if rs else None
            if rr is None or bw[max(rr - th, 0):rr + th + 1].max() < 1.2 * th:
                notes.append(f"{name} end hidden (no cap of this colour shows; under the {over or 'marker'})")
            else:
                ends[name] = rr
        if "upper" in ends and "lower" in ends:
            capt = th / 2
            rec.update(bar_hi=ax.val(ends["upper"] + capt), bar_lo=ax.val(ends["lower"] - capt),
                       bar_hi_outer=ax.val(ends["upper"] - 1) + ax.misfit,
                       bar_lo_outer=ax.val(ends["lower"] + 1) - ax.misfit)
            rec["note"] += "; error bar ends read"
        elif notes:
            rec["note"] += "; " + "; ".join(notes)
        out.append(rec)
    return out
