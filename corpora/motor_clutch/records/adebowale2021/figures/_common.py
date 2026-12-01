"""Shared reading code for the figures of adebowale2021 (vector plots, GraphPad style).

Each reading file in this folder names one panel and the printed tick labels it
matched, and calls a function here.  Everything else comes from the image:

  axes      boxgraph.digitize.find_axes finds the plot spines and the major
            tick marks; the labelled ticks are matched in pixel order to the
            printed labels given by the reading file (the only values typed in
            from the paper).  A linear or log10 fit of pixel against value is
            the calibration; its misfit (at least half a pixel) enters every
            interval.
  medians   (scatter plots with a median line per category) the category
            positions are the major ticks of the x axis, numbered 0, 1, ...
            from the left.  In a band of columns around each category the
            median line is the row-run of dark pixels (at least 25 in a row)
            whose dark extent lies inside the band, is roughly centred on the
            category (within `centre_tol` px) and is at least `min_width` px
            wide; the significance bar, the asterisks and the spines cross the
            band's edge and fail that test.  Markers can hide parts of the
            line.  The value is the centre row of the run; the 95% interval
            is half the thickest line found in the panel (markers can hide
            rows of a thinner-looking one) plus the calibration misfit.
  markers   points of one colour; a marker with its error bar is one
            connected blob.  The marker rows are those at least 60% as wide
            as the widest row; the marker centre is their middle.  The bar
            ends are the outermost rows of the blob, less half the cap
            thickness (the cap is a line of the blob's colour); the ends are
            widened by the cap thickness for their reading precision.
"""
import math

import numpy as np
from scipy import ndimage as ndi

from boxgraph import digitize as dg


def calibrate(img, xlabels, ylabels, xscale="linear", yscale="linear"):
    """Plot box and axes.  `xlabels` None for a categorical x axis."""
    fa = dg.find_axes(img)
    yt = sorted(fa.y_ticks)
    if len(yt) != len(ylabels):
        raise dg.CalibrationError(f"found {len(yt)} labelled y ticks, expected {len(ylabels)}: {yt}")
    yax = dg.Axis(yscale, [(p, float(v)) for p, v in zip(yt, ylabels)])
    xax = None
    if xlabels is not None:
        xt = sorted(fa.x_ticks)
        if len(xt) != len(xlabels):
            raise dg.CalibrationError(f"found {len(xt)} labelled x ticks, expected {len(xlabels)}: {xt}")
        xax = dg.Axis(xscale, [(p, float(v)) for p, v in zip(xt, xlabels)])
    return fa, xax, yax


def left_ticks(img, fa, max_len=60):
    """Tick marks on the left of the y spine (raster figures with thick spines, where
    find_axes finds none): (row centre, length) of each group of rows with a dark run
    reaching left from the spine."""
    d = dark_mask(img, level=120)
    c = int(fa.box[0]) - 1
    while c > 0 and d[int((fa.box[1] + fa.box[3]) / 2), c]:
        c -= 1                                   # outer edge of the spine
    lens = {}
    for r in range(int(fa.box[1]) - 8, int(fa.box[3]) + 8):
        n = 0
        while n < max_len and c - n >= 0 and d[r, c - n]:
            n += 1
        if 3 <= n < max_len:
            lens[r] = n
    groups = dg._runs(np.array(sorted(lens))) if lens else []
    return [((s + e + 1) / 2, max(lens[r] for r in range(s, e + 1))) for s, e in groups]


def log_axis_from_ticks(ticks, top, bottom, tol=4.0):
    """A log10 y axis from every tick mark (majors and the 2-9 minors) of a raster
    figure whose tick lengths are too blurred to tell majors from minors.  `top`
    and `bottom` are the printed labels at the ends of the axis.  A grid search
    over the decade length and the row of `top` finds the placement under which
    most ticks sit within `tol` px of a predicted tick; those matched ticks, with
    their values, are the calibration marks."""
    rows = np.array(sorted(p for p, _ in ticks))
    ndec = round(math.log10(float(top) / float(bottom)))
    vals = [float(bottom) * 10 ** k * m for k in range(ndec) for m in range(1, 10)] + [float(top)]
    lv = np.log10(vals) - math.log10(float(top))       # <= 0
    span = rows.max() - rows.min()
    best = None
    for D in np.arange(0.8 * span / ndec, 1.2 * span / ndec, 0.25):
        for r0 in np.arange(rows.min() - 0.1 * D, rows.min() + 0.1 * D, 0.25):
            pred = r0 - lv * D
            dist = np.abs(rows[:, None] - pred[None, :])
            j = dist.argmin(axis=1)
            ok = dist[np.arange(len(rows)), j] <= tol
            score = (ok.sum(), -dist[np.arange(len(rows)), j][ok].sum())
            if best is None or score > best[0]:
                best = (score, [(float(rows[i]), vals[j[i]]) for i in range(len(rows)) if ok[i]])
    marks = best[1]
    if len(marks) < 4:
        raise dg.CalibrationError(f"only {len(marks)} ticks matched a log scale")
    return dg.Axis("log10", marks)


def major_left_ticks(img, fa):
    t = left_ticks(img, fa)
    longest = max(n for _, n in t)
    return [p for p, n in t if n >= 0.8 * longest]


def _misfit(ax):
    return max(ax.residual_px, 0.5)


def _interval(ax, row, half_px):
    """Value at a row and its interval for +-half_px (rows grow downward)."""
    a, b = ax.to_value(row + half_px), ax.to_value(row - half_px)
    return ax.to_value(row), min(a, b), max(a, b)


def dark_mask(img, level=100):
    f = img.astype(float)
    return (f.max(axis=2) < level) & ((f.max(axis=2) - f.min(axis=2)) < 60)


def category_ticks(img, fa, min_len=12):
    """Tick marks hanging below the x axis, away from the box corners: column centres."""
    d = dark_mask(img)
    r = int(round(fa.box[3])) + 12         # below the axis spine (and a marker sitting on it)
    cols = []
    for c in range(int(fa.box[0]) + 8, int(fa.box[2]) - 8):
        n = 0
        while r + n < d.shape[0] and d[r + n, c]:
            n += 1
        if n >= min_len and not d[r + n + 2:r + n + 6, c].any():
            cols.append(c)
    return [(s + e + 1) / 2 for s, e in dg._runs(np.array(cols))] if cols else []


def medians(img, ylabels, yscale="linear", band=None, centre_tol=60, min_width=None):
    """Median lines of a categorical scatter plot.  Returns one reading per category."""
    fa, _, yax = calibrate(img, None, ylabels, yscale=yscale)
    cats = category_ticks(img, fa)
    if len(cats) < 2:
        raise dg.CalibrationError("fewer than two category ticks found")
    spacing = min(np.diff(cats))
    half = band if band is not None else 0.42 * spacing
    min_w = min_width if min_width is not None else 0.6 * half
    d = dark_mask(img)
    c0, r0, c1, r1 = fa.box
    out = []
    for k, xc in enumerate(cats):
        lo_c, hi_c = int(round(xc - half)), int(round(xc + half))
        rows = []
        for r in range(int(r0) + 6, int(r1) - 6):
            cols = np.nonzero(d[r, lo_c:hi_c])[0]
            if len(cols) < 25:
                continue
            a, b = cols.min() + lo_c, cols.max() + lo_c
            inside = a > lo_c + 3 and b < hi_c - 4      # the significance bar and spines cross the band edge
            if inside and b - a >= min_w and abs((a + b) / 2 - xc) <= centre_tol:
                rows.append(r)
        runs = dg._runs(np.array(rows)) if rows else []
        runs = [(s, e) for s, e in runs if e - s + 1 >= 3]
        if len(runs) != 1:
            out.append({"x": k, "y": None, "note": f"category {k}: {len(runs)} candidate median lines"})
            continue
        s, e = runs[0]
        out.append({"x": k, "run": (s, e), "xc": float(xc)})
    # markers can hide rows of a line: every line is given the thickest line's thickness
    full = max((r["run"][1] - r["run"][0] + 1 for r in out if "run" in r), default=0)
    for r in out:
        if "run" not in r:
            continue
        s, e = r.pop("run")
        xc = r.pop("xc")
        row = (s + e + 1) / 2
        y, lo, hi = _interval(yax, row, full / 2 + _misfit(yax))
        r.update({"y": y, "lo": lo, "hi": hi, "px": [xc, float(row)],
                  "note": f"median line rows {s}-{e} seen ({e - s + 1} px); interval for {full} px"})
    return out


def open_bars(img, colors, ylabels, yscale="log10", tol=110):
    """Open (outlined) bars, one per colour, with s.e.m. caps of the same colour.

    The y axis (log10) is calibrated on all the tick marks left of the spine
    (log_axis_from_ticks; `ylabels` gives the labels at its ends).  A bar's
    sides are the columns whose colour run is at least 60% of the longest; its
    top is the topmost row run where the colour covers 70% of the span between
    the sides; the value is the centre of that outline (its thickness, plus the
    misfit, is the interval).  Error-bar caps are row runs of the colour, centred
    in the bar, 25-70% of its width, standing alone (the rows 8 px above and
    below are less than half as wide); the nearest above the top and the nearest
    below it are the bar ends.  If either is not found the bar is reported as
    hidden (in the plotted points or the outline) and the ends are those of the
    outline's thickness."""
    fa = dg.find_axes(img)
    yax = log_axis_from_ticks(left_ticks(img, fa), ylabels[0], ylabels[-1])
    out = []
    for k, col in enumerate(colors):
        m = dg._restrict(dg.color_mask(img, col, tol), fa.box, inset=2)
        vc = m.sum(axis=0)
        sides = np.nonzero(vc >= 0.6 * vc.max())[0]
        a, b = int(sides.min()), int(sides.max())
        width = b - a + 1
        rc = m[:, a:b + 1].sum(axis=1)
        tops = dg._runs(np.nonzero(rc >= 0.7 * width)[0])
        tops = [t for t in tops if t[1] < fa.box[3] - 20]
        if not tops:
            out.append({"x": k, "y": None, "note": "no bar top found"})
            continue
        s, e = tops[0]
        row = (s + e + 1) / 2
        thick = e - s + 1
        y, lo, hi = _interval(yax, row, thick / 2 + _misfit(yax))
        xc = (a + b) / 2
        # caps
        caps = []
        for r in range(int(fa.box[1]) + 3, int(fa.box[3]) - 3):
            cols = np.nonzero(m[r, a:b + 1])[0]
            if len(cols) == 0:
                continue
            ln, cs, ce = dg._longest_run(m[r, a:b + 1], gap=1)
            if not (0.25 * width <= ln <= 0.7 * width) or abs(a + (cs + ce) / 2 - xc) > 0.1 * width:
                continue
            if r - 8 < 0 or r + 8 >= m.shape[0]:
                continue
            if m[r - 8, a:b + 1].sum() < 0.5 * ln and m[r + 8, a:b + 1].sum() < 0.5 * ln:
                caps.append(r)
        cap_runs = [((cs + ce + 1) / 2, ce - cs + 1) for cs, ce in dg._runs(np.array(caps))] if caps else []
        above = [c for c in cap_runs if c[0] < s]
        below = [c for c in cap_runs if c[0] > e]
        rd = {"x": k, "y": y, "lo": lo, "hi": hi, "px": [float(xc), float(row)],
              "note": f"bar columns {a}-{b}, top outline rows {s}-{e}"}
        if above and below:
            (rh, th), (rl, tl) = above[-1], below[0]
            rd["bar_hi"], rd["bar_lo"] = yax.to_value(rh), yax.to_value(rl)
            w1, w2 = th / 2 + _misfit(yax), tl / 2 + _misfit(yax)
            rd["bar_hi_outer"] = yax.to_value(rh - w1)
            rd["bar_lo_outer"] = yax.to_value(rl + w2)
            rd["note"] += f"; caps at rows {rh:.1f} and {rl:.1f}"
        else:
            rd["bar_hi"], rd["bar_lo"] = hi, lo
            rd["bar_hi_outer"], rd["bar_lo_outer"] = hi, lo
            rd["note"] += "; error bar hidden (in the points or the outline): taken as the outline's thickness"
        out.append(rd)
    return out


def markers(img, color, xlabels, ylabels, xscale="linear", yscale="linear", tol=90, open_px=7,
            min_px=14, legend_text=True):
    """Markers of one colour drawn over lines of the same colour: a morphological
    opening (a square of 2*open_px+1) removes lines thinner than that and keeps
    the markers; each remaining blob of marker size is one point, at the centre
    of its bounding box.  With `legend_text`, a blob with black text just to its
    right is a legend entry and is left out.  Interval: a quarter of the marker
    size (where its centre is, for an overlapped or clipped marker) plus the
    calibration misfit."""
    fa, xax, yax = calibrate(img, xlabels, ylabels, xscale, yscale)
    m = dg._restrict(dg.color_mask(img, color, tol), fa.box, inset=2)
    k = 2 * open_px + 1
    m = ndi.binary_opening(m, structure=np.ones((k, k), bool))
    lab, n = ndi.label(m)
    d = dark_mask(img)
    out = []
    for i, sl in enumerate(ndi.find_objects(lab)):
        h = sl[0].stop - sl[0].start
        w = sl[1].stop - sl[1].start
        if h < min_px or w < min_px:
            continue
        rc = (sl[0].start + sl[0].stop) / 2
        cc = (sl[1].start + sl[1].stop) / 2
        if legend_text:
            win = d[max(0, int(rc - h)):int(rc + h), int(cc + w):int(cc + 6 * w)]
            if win.sum() > 0.5 * h * w:
                continue
        half = 0.25 * max(h, w) + _misfit(yax)
        y, lo, hi = _interval(yax, rc, half)
        out.append({"x": xax.to_value(cc), "y": y, "lo": lo, "hi": hi, "px": [float(cc), float(rc)],
                    "note": f"marker {w}x{h} px"})
    out.sort(key=lambda r: r["x"])
    return out


def markers_with_bars(img, color, xlabels, ylabels, xscale="linear", yscale="linear", tol=70,
                      min_px=10, bars=True):
    """Markers of one colour, each with its vertical error bar in the same colour."""
    fa, xax, yax = calibrate(img, xlabels, ylabels, xscale, yscale)
    m = dg._restrict(dg.color_mask(img, color, tol), fa.box, inset=2)
    lab, n = ndi.label(m)
    out = []
    for sl_i, sl in enumerate(ndi.find_objects(lab)):
        comp = lab[sl] == sl_i + 1
        h, w = comp.shape
        if h < min_px or w < min_px:
            continue
        widths = comp.sum(axis=1)
        # wide rows: the marker and the two caps; the marker is the tallest run of them
        runs = dg._runs(np.nonzero(widths >= 0.5 * widths.max())[0])
        run = max(runs, key=lambda r: r[1] - r[0])
        rc = sl[0].start + (run[0] + run[1] + 1) / 2
        cols = np.nonzero(comp[run[0]:run[1] + 1].any(axis=0))[0]
        cc = sl[1].start + (cols.min() + cols.max() + 1) / 2
        x = xax.to_value(cc)
        dx = max(_misfit(xax), 1.0)
        size = run[1] - run[0] + 1
        y, lo, hi = _interval(yax, rc, 0.5 + _misfit(yax) + 0.05 * size)
        rd = {"x": x, "y": y, "lo": lo, "hi": hi, "px": [float(cc), float(rc)],
              "note": f"marker {size} px; x +-{dx * abs(xax.b) * math.log(10) * x if xax.scale == 'log10' else dx * abs(xax.b):.3g}"}
        if bars:
            above = [r for r in runs if r[1] < run[0]]
            below = [r for r in runs if r[0] > run[1]]
            if above and below:
                cap = max(above[0][1] - above[0][0] + 1, below[-1][1] - below[-1][0] + 1)
                r_hi = sl[0].start + (above[0][0] + above[0][1] + 1) / 2
                r_lo = sl[0].start + (below[-1][0] + below[-1][1] + 1) / 2
            if not (above and below):
                rd["note"] += "; error bar hidden in the marker"
                rd["bar_hi"], rd["bar_lo"] = hi, lo
                rd["bar_hi_outer"], rd["bar_lo_outer"] = hi, lo
            else:
                rd["bar_hi"] = yax.to_value(r_hi)
                rd["bar_lo"] = yax.to_value(r_lo)
                w = cap / 2 + _misfit(yax)
                rd["bar_hi_outer"] = max(yax.to_value(r_hi - w), yax.to_value(r_hi + w))
                rd["bar_lo_outer"] = min(yax.to_value(r_lo - w), yax.to_value(r_lo + w))
        out.append(rd)
    out.sort(key=lambda r: r["x"])
    return out
