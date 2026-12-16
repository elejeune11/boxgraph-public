"""Shared reading code for the parameter figures of Connor & Stevens (1971c), Figs. 1-5 and 8.

The figures are scans of black line drawings: straight-line segments joining data points (open
or filled markers), a horizontal x axis with ticks pointing down, and a vertical y axis (inside
the plot, at 0 mV, or at its left edge) with ticks crossing it.

Calibration, from the image only:
- ink is every pixel darker than halfway between the paper and the darkest ink;
- the x axis is the lowest band of rows whose longest ink run is at least 80% of the longest in
  the crop; the y axis is the band of columns whose longest vertical run is at least 80% of the
  longest (or, where the caller says so, the band nearest a given column);
- x ticks: columns along the x axis where an ink run of tick length starts just below the axis
  band; y ticks: rows along the y axis where an ink run of tick length starts just beside it
  (on the side the caller names). Runs are grouped into ticks; a group wider than a tick (a
  curve crossing the axis) is dropped. Where more candidates than labels are found (a marker or a
  line touching the axis), the subset whose straight-line fit to the labels has the smallest
  largest misfit is kept. The ticks are matched in order to the
  printed labels the caller passes (left to right, bottom to top) and a straight line is
  fitted; its largest misfit in pixels widens every interval.

Reading a line:
- the axis bands, the ink below the x axis (tick labels), the tick marks beside the y axis and
  everything outside the caller's box are removed; enclosed holes smaller than a marker
  (open circles and squares) are filled, so a marker reads as a solid blob centred on its data
  point;
- the line is followed column by column from a seed point on it (boxgraph.digitize.trace),
  bridging the gap where it crosses the removed y axis;
- the value at x is the centre of the followed run in that column; its 95% interval is the
  run's half-height (half the line or marker), plus half a pixel, plus the slope times the x
  misfit, plus the y misfit. Where the run reaches the removed x axis (a line ending on the
  axis), its lower edge is lost with the axis, so the centre is taken one typical half-height
  (the median over the followed line) below its upper edge, and no lower than the axis.
"""

from __future__ import annotations

import numpy as np
from scipy import ndimage as ndi

from boxgraph import digitize as D


def ink_mask(image):
    g = image[..., :3].astype(float).mean(axis=2)
    return g < D.dark_threshold(g)


def _groups(idx, max_width):
    """Consecutive positions grouped; centre of each group no wider than max_width."""
    out, cur = [], []
    for p in list(idx) + [None]:
        if cur and (p is None or p != cur[-1] + 1):
            if len(cur) <= max_width:
                out.append((cur[0] + cur[-1]) / 2 + 0.5)
            cur = []
        if p is not None:
            cur.append(p)
    return out


def _bands(flags):
    out, cur = [], []
    for i, f in enumerate(list(flags) + [False]):
        if f:
            cur.append(i)
        elif cur:
            out.append((cur[0], cur[-1]))
            cur = []
    return out


def _run_from(line, gap=2):
    k = 0
    while k < gap and k < len(line) and not line[k]:
        k += 1
    n = 0
    while k + n < len(line) and line[k + n]:
        n += 1
    return n


def _best_subset(cands, labels, reverse):
    """Where more tick candidates are found than labels (a marker or line touching the axis),
    the subset, in order, whose straight-line fit to the labels has the smallest largest misfit."""
    from itertools import combinations

    c = sorted(cands, reverse=reverse)
    if len(c) <= len(labels):
        return c
    best, err = c, float("inf")
    for sub in combinations(c, len(labels)):
        b, a = np.polyfit(sub, labels, 1)
        e = float(np.max(np.abs(np.array(sub) - (np.array(labels) - a) / b)))
        if e < err:
            best, err = list(sub), e
    return best


def calibrate(image, xlabels, ylabels, y_side="left", ycol_hint=None, tick=(12, 160), tick_width=45,
              xrow_hint=None, x_side="below", x_skip_yaxis=False):
    ink = ink_mask(image)
    H, W = ink.shape
    rl = np.array([D._longest_run(ink[r])[0] for r in range(H)])
    if xrow_hint is None:
        xb = _bands(rl >= 0.8 * rl.max())[-1]
    else:
        xb = min(_bands(rl >= 0.5 * rl[max(0, xrow_hint - 40):xrow_hint + 40].max()),
                 key=lambda b: abs((b[0] + b[1]) / 2 - xrow_hint))
    r0, r1 = xb
    _, xc0, xc1 = D._longest_run(ink[(r0 + r1) // 2])
    cl = np.array([D._longest_run(ink[:, c])[0] for c in range(W)])
    if ycol_hint is None:
        yb = max(_bands(cl >= 0.8 * cl.max()), key=lambda b: cl[b[0]:b[1] + 1].max())
    else:
        lo = max(0, ycol_hint - 60)
        loc = cl[lo:ycol_hint + 60].max()
        yb = min(_bands(cl >= 0.8 * loc), key=lambda b: abs((b[0] + b[1]) / 2 - ycol_hint))
    c0, c1 = yb
    _, yr0, yr1 = D._longest_run(ink[:, (c0 + c1) // 2])
    tmin, tmax = tick
    xr = range(max(0, xc0 - 30), min(W, xc1 + 30))  # a tick may stand at either end of the axis
    below = {c: _run_from(ink[r1 + 1:, c]) for c in xr}
    above = {c: _run_from(ink[:r0, c][::-1]) for c in xr}
    if x_side == "below":
        xlen = below
    elif x_side == "above":
        xlen = above
    else:  # ticks on either side: the side where the run has tick length
        xlen = {c: below[c] if tmin <= below[c] <= tmax else above[c] for c in below}
    if x_skip_yaxis:  # the y axis continuing below the x axis is not a tick
        xlen = {c: n for c, n in xlen.items() if not (c0 - 10 <= c <= c1 + 10)}
    xt = _groups(sorted(c for c, n in xlen.items() if tmin <= n <= tmax), tick_width)
    if y_side == "left":
        ylen = {r: _run_from(ink[r, :c0][::-1]) for r in range(0, r0 - 5)}
    else:
        ylen = {r: _run_from(ink[r, c1 + 1:]) for r in range(0, r0 - 5)}
    yt = _groups(sorted(r for r, n in ylen.items() if tmin <= n <= tmax), tick_width)
    xt = _best_subset(xt, xlabels, reverse=False)
    yt = _best_subset(yt, ylabels, reverse=True)
    if len(xt) != len(xlabels):
        raise RuntimeError(f"x ticks {[round(v) for v in xt]} do not match labels {xlabels}")
    if len(yt) != len(ylabels):
        raise RuntimeError(f"y ticks {[round(v) for v in yt]} do not match labels {ylabels}")
    xa = D.Axis("linear", list(zip(sorted(xt), xlabels)))
    ya = D.Axis("linear", list(zip(sorted(yt, reverse=True), ylabels)))
    tl = int(np.median([n for n in ylen.values() if tmin <= n <= tmax])) if yt else 0
    return dict(ink=ink, xa=xa, ya=ya, xband=(r0, r1), yband=(c0, c1), tick_len=tl, H=H, W=W,
                xt=sorted(xt), yt=sorted(yt))


def line_mask(cal, box=None, fill_max=None, keep_yaxis=False):
    ink = cal["ink"].copy()
    r0, r1 = cal["xband"]
    c0, c1 = cal["yband"]
    ink[r0 - 3:, :] = False
    if not keep_yaxis:
        t = cal["tick_len"] + 4
        ink[:, max(0, c0 - t):c1 + t + 1] = False
    if box is not None:
        b0, q0, b1, q1 = box
        m = np.zeros_like(ink)
        m[q0:q1, b0:b1] = True
        ink &= m
    if fill_max is None:
        fill_max = (0.03 * cal["W"]) ** 2
    holes = ndi.binary_fill_holes(ink) & ~ink
    lab, n = ndi.label(holes)
    if n:
        sizes = ndi.sum(holes, lab, range(1, n + 1))
        small = np.isin(lab, 1 + np.flatnonzero(sizes <= fill_max))
        ink |= small
    return ink


def read_traced(cal, mask, at, seed, max_gap=None, what="the line"):
    if max_gap is None:
        c0, c1 = cal["yband"]
        max_gap = (c1 - c0) + 2 * cal["tick_len"] + 20
    seeds = [seed] if isinstance(seed[0], (int, float)) else list(seed)
    xa = cal["xa"]
    path = {}
    for s in seeds:  # a later seed only fills columns the earlier ones did not reach
        # a seed (column, row, x_lo, x_hi) keeps only what it follows between x_lo and x_hi
        lim = sorted((xa.to_pixel(s[2]), xa.to_pixel(s[3]))) if len(s) == 4 else (-1e9, 1e9)
        for c, v in D.trace(mask, s[:2], max_gap=max_gap).items():
            if lim[0] <= c <= lim[1]:
                path.setdefault(c, v)
    xa, ya = cal["xa"], cal["ya"]
    mx, my = max(xa.residual_px, 0.5), max(ya.residual_px, 0.5)
    typical = float(np.median([h for _, h, a in path.values() if not a])) if path else 0.0
    cut = cal["xband"][0] - 4  # rows from here down were removed with the x axis
    out = []
    for x in at:
        pc = xa.to_pixel(x)
        col = int(np.floor(pc))
        if col not in path:
            out.append({"x": x, "y": None, "note": f"{what} followed from the seed does not reach x = {x:g}"})
            continue
        centre, half, amb = path[col]
        clipped = centre + half >= cut
        if clipped:  # the line's lower edge was removed with the axis: centre from its upper edge
            centre, half = min(centre - half + typical, cut), typical
        nb = [path[k][0] for k in (col - 3, col + 3) if k in path]
        slope = (nb[-1] - nb[0]) / 6 if len(nb) == 2 else 0.0
        h = half + 0.5 + abs(slope) * (abs(pc - (col + 0.5)) + mx) + my
        y = ya.to_value(centre)
        a, b = ya.to_value(centre - h), ya.to_value(centre + h)
        note = (f"x ticks misfit {xa.residual_px:.1f} px, y ticks misfit {ya.residual_px:.1f} px; "
                f"run half-height {half:.1f} px")
        if amb:
            note += "; ambiguous: merged with other ink here, interval covers the merged run"
        if clipped:
            note += "; the line runs into the x axis here: centre taken one typical half-width below its upper edge"
        out.append({"x": x, "y": float(y), "lo": float(min(a, b)), "hi": float(max(a, b)),
                    "px": [float(pc), float(centre)], "px_lo": float(centre - h), "px_hi": float(centre + h),
                    "note": note})
    return out


def load(name):
    """Import a sibling module of this folder (figure code is loaded by path)."""
    import importlib.util
    import os

    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), name + ".py")
    spec = importlib.util.spec_from_file_location(name, p)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m
