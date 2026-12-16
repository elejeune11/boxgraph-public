"""Shared reading code for the box plots of Hoshi, Zagotta & Aldrich (1990), Figs. 3 and 4.

Each panel is a scan of black box plots: a vertical y axis with small tick marks on both sides
of it, and one box per channel, evenly spaced to the right of the axis, with no x ticks. A box
is an outlined rectangle (the middle half of the data) with a stippled band (the 95% confidence
interval of the median), a solid horizontal line at the median and whiskers with short caps.
Where the data are tightly clustered a box collapses into a short thick bar.

Calibration, from the image only:
- ink is every pixel darker than halfway between the paper and the darkest ink;
- the y axis is followed row by row: in each row, the ink run nearest the column with the most
  ink; its centre is fitted as a straight line in the row (the scan is slightly skewed);
- tick marks are rows where that run is wider than the axis line by at least a third of its
  width; consecutive rows are grouped into one tick; if more ticks than labels are found the
  evenly spaced subset is kept (boxgraph.digitize.regular_ticks);
- the ticks are matched bottom to top to the printed labels the caller passes and a straight
  line is fitted; its largest misfit in pixels widens every interval.

Reading a box:
- boxes are the groups of ink columns right of the axis (wider than a whisker cap's minimum),
  inside the plotted rows; they are taken left to right as positions 1, 2, ...;
- in the middle 80% of a box's columns, a row is a "line row" when at least 85% of those
  columns are ink. Line rows are grouped into horizontal lines at least 40% of the axis line's
  width tall (the stipple's dot rows are thinner). The outline's top and bottom edges, the
  median and the whisker caps (as wide as the box) are all such lines;
- the outlined box is the longest run of rows where both vertical sides of the box carry ink;
  lines outside it (the caps) are dropped;
- three or more lines: the median is the inner line closest to the middle of the top and
  bottom lines (the outline's own edges); fewer: the median lies on an edge or the box has
  collapsed into a bar, and the value is the centre from the first line's top to the last
  line's bottom, its interval that whole height;
- the 95% interval is the half-height of the chosen line (or the half-span of the ambiguous
  range), plus half a pixel, plus the calibration misfit.
"""

from __future__ import annotations

import numpy as np

from boxgraph import digitize as D


def ink_mask(image):
    g = image[..., :3].astype(float).mean(axis=2)
    return g < D.dark_threshold(g)


def _groups(idx, gap=1):
    out, cur = [], []
    for p in list(idx) + [None]:
        if cur and (p is None or p - cur[-1] > gap):
            out.append((cur[0], cur[-1]))
            cur = []
        if p is not None:
            cur.append(p)
    return out


def axis(ink):
    """The y axis: per-row centre and width of the ink run nearest the most-inked column."""
    v = ink.sum(axis=0)
    c0 = int(np.argmax(v))
    rows, centres, widths = [], [], []
    for r in range(ink.shape[0]):
        lo, hi = max(c0 - 25, 0), min(c0 + 26, ink.shape[1])
        seg = ink[r, lo:hi]
        if not seg.any():
            continue
        idx = np.where(seg)[0] + lo
        near = idx[np.argmin(np.abs(idx - c0))]
        a = b = near
        while a - 1 >= lo and ink[r, a - 1]:
            a -= 1
        while b + 1 < hi and ink[r, b + 1]:
            b += 1
        rows.append(r)
        centres.append((a + b) / 2)
        widths.append(b - a + 1)
    rows, centres, widths = map(np.asarray, (rows, centres, widths))
    # the axis proper is the longest stretch of consecutive rows
    runs = _groups(rows.tolist(), gap=3)
    r0, r1 = max(runs, key=lambda g: g[1] - g[0])
    keep = (rows >= r0) & (rows <= r1)
    rows, centres, widths = rows[keep], centres[keep], widths[keep]
    base = float(np.median(widths))
    fit = np.polyfit(rows, centres, 1)
    return rows, widths, base, fit, (r0, r1)


def calibrate(image, ylabels):
    """Fit the y axis: (row -> value function, value -> row, misfit in rows, axis info)."""
    ink = ink_mask(image)
    rows, widths, base, fit, (r0, r1) = axis(ink)
    wide = rows[widths >= base + max(3.0, base / 3)]
    cands = [(a + b) / 2 for a, b in _groups(wide.tolist(), gap=2)]
    labels = [float(s) for s in ylabels]
    if len(cands) > len(labels):
        cands = D.regular_ticks(cands)
    if len(cands) != len(labels):
        raise ValueError(f"found {len(cands)} y ticks {cands}, expected {len(labels)}")
    ticks = sorted(cands, reverse=True)  # bottom first
    k, b = np.polyfit(ticks, labels, 1)
    misfit = float(np.max(np.abs(np.polyval([k, b], ticks) - labels)) / abs(k))
    return {"k": k, "b": b, "misfit": misfit, "ticks": ticks, "axis_fit": fit,
            "axis_rows": (r0, r1), "axis_width": base, "ink": ink}


def boxes(cal, min_width=12):
    """Column spans of the boxes right of the axis, left to right."""
    ink = cal["ink"]
    r0, r1 = cal["axis_rows"]
    top = int(min(cal["ticks"])) - 40
    bot = int(max(cal["ticks"])) + 10
    axis_col = np.polyval(cal["axis_fit"], (r0 + r1) / 2)
    c_start = int(axis_col + cal["axis_width"] + 25)
    sub = ink[max(top, 0):bot, c_start:]
    cols = np.where(sub.sum(axis=0) > 0)[0]
    spans = [(a + c_start, b + c_start) for a, b in _groups(cols.tolist(), gap=4) if b - a + 1 >= min_width]
    return spans, (max(top, 0), bot)


def read_box(cal, span, rows_range):
    """The median of one box: (value, lo, hi, row, row_lo, row_hi, note)."""
    ink = cal["ink"]
    c0, c1 = span
    w = c1 - c0 + 1
    inner = ink[rows_range[0]:rows_range[1], c0 + w // 10: c1 - w // 10 + 1]
    frac = inner.mean(axis=1)
    line_rows = np.where(frac >= 0.85)[0]
    min_h = max(3, int(round(0.4 * cal["axis_width"])))
    lines = [(a + rows_range[0], b + rows_range[0]) for a, b in _groups(line_rows.tolist(), gap=1)
             if b - a + 1 >= min_h]
    # the outlined box: the longest run of rows where both vertical sides carry ink
    e = max(3, w // 25)
    sides = ink[:, c0:c0 + e].any(axis=1) & ink[:, c1 - e + 1:c1 + 1].any(axis=1)
    side_rows = [r for r in range(rows_range[0], rows_range[1]) if sides[r]]
    if side_rows:
        b0, b1 = max(_groups(side_rows, gap=2), key=lambda g: g[1] - g[0])
        lines = [L for L in lines if L[1] >= b0 - 2 and L[0] <= b1 + 2]
    misfit = cal["misfit"]

    def val(r):
        return float(np.polyval([cal["k"], cal["b"]], r))

    if not lines:
        return None
    if len(lines) >= 3:
        topl, botl = lines[0], lines[-1]
        mid = ((topl[0] + topl[1]) / 2 + (botl[0] + botl[1]) / 2) / 2
        inner_lines = lines[1:-1]
        m = min(inner_lines, key=lambda L: abs((L[0] + L[1]) / 2 - mid))
        r = (m[0] + m[1]) / 2
        half = (m[1] - m[0] + 1) / 2 + 0.5 + misfit
        note = f"median line between the box edges ({len(lines)} lines found)"
    else:
        a, b = lines[0][0], lines[-1][1]
        r = (a + b) / 2
        half = (b - a + 1) / 2 + 0.5 + misfit
        note = ("collapsed box: centre of the bar, interval its full height" if len(lines) == 1 else
                "two lines: the median lies on a box edge or the box is collapsed; interval spans both")
    y, ylo, yhi = val(r), val(r + half), val(r - half)
    return y, min(ylo, yhi), max(ylo, yhi), r, r - half, r + half, note


def read_panel(image, at, ylabels):
    cal = calibrate(image, ylabels)
    spans, rows_range = boxes(cal)
    out = []
    for s in at:
        i = int(round(float(s)))
        if i < 1 or i > len(spans):
            out.append({"x": float(s), "y": None, "note": f"only {len(spans)} boxes found"})
            continue
        got = read_box(cal, spans[i - 1], rows_range)
        if got is None:
            out.append({"x": float(s), "y": None, "note": "no median line found"})
            continue
        y, lo, hi, r, rlo, rhi, note = got
        col = (spans[i - 1][0] + spans[i - 1][1]) / 2
        out.append({"x": float(s), "y": y, "lo": lo, "hi": hi, "px": [col, r],
                    "px_lo": rlo, "px_hi": rhi, "note": note})
    return out
