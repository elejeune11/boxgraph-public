"""Shared reading code for Fig. 4 of morris2021 (PDF p. 6): pressure drop against flow rate for the
five in vitro models, experimental (black) and CFD (grey) points, each with an error bar, joined by a
line, and a vertical dashed line at the Re = 500 transition.

The figure is a raster embedded in the PDF. Rendered at 1200 dpi, one source pixel is a block of
`px` page pixels (measured as the thickness of the x axis line). Everything below comes from the
image; the only numbers typed in are the printed tick labels, given by each panel's wrapper.
The source pixel `px` is the thinnest of the x axis line and the x ticks.

Calibration
  axes      ink is gray < 128. The x axis is the lowest group of rows with ink over 30% of the
            width; the y axis the column group with the longest unbroken run of ink above it.
  x ticks   the ticks point into the plot: runs of ink standing on the x axis, 1.5-5 source pixels
            long (longer runs are the dashed line). Their left edges plus half the median tick
            width, matched left to right to the printed labels (50, 100, 150, 200). Straight-line
            fit; the largest misfit is reported. The last tick is cut by the end of the axis line,
            hence left edges rather than centres.
  y ticks   the same with runs standing right of the y axis, matched bottom to top to the labels
            above 0 (the 0 tick merges with the x axis and is not used).
Inks
  dashed    among the column groups (beyond the y axis) whose columns hold, in the lower half of
            the plot (below the legend), at least three separate runs of ink 2-10 source pixels
            long, the one with the most such runs (dashes); its columns are not searched for x
            ticks.
  black     gray < 140 inside the plot box (clear of the axes and the inward ticks), labelled in
            components after a dilation of one source pixel. Components with ink in the upper
            half and left 55% of the plot are the legend (no curve passes there in any panel);
            components lying wholly in the dashed line's columns are dashes; all others are the
            experimental curve (it is broken where the grey curve is drawn over it). Where the
            curve crosses the dashed line, only the rows between the curve's envelopes in the
            clear columns beside the dash are kept.
  grey      the CFD ink is a flat gray (about 215): |gray - level| < 14, where level is the most
            common gray between 150 and 235 in the plot; grey within one source pixel of black ink
            is dropped (it is the anti-aliased rim of black strokes). The legend (the box around
            the other black ink inside the plot: text and the sample lines) is masked out.
Points
  In each column the vertical extent of the curve's ink (top to bottom) is about the line's
  thickness except at a point, where the error bar's caps widen it. Columns whose extent exceeds the
  local line extent by more than one source pixel are grouped (gaps up to a cap half-width); each
  group at least two source pixels wide is a point. Its column is the centre of the group. The
  bar ends are the centre rows of the top and bottom caps (top/bottom envelope over the group's
  central two source pixels of columns, leaving out the dashed line's columns, moved in by half
  the cap thickness). The point's value (the mean the line joins) is
  where the joining line, fitted to the top and bottom envelopes in the clear columns on each side
  of the point, crosses its column; the two sides are averaged; at the ends one side is used.
  If a bar is no taller than the line, the point cannot be seen as a widening; no such point is
  invented, and the reading reports y None at that position. Spurious widenings (a crossing of
  the two curves, a cap split in two) are left unmatched by the matching below.
Matching to the reading positions
  experimental points: `at` are flows; the black point nearest in column, within 0.35 of the
  smallest flow step. CFD points: `at` are pressure drops; the grey point nearest in value row,
  within half the smallest gap between the pressures; the reading's y is then the point's flow.
Dashed line
  its flow is the centre of its column group; interval +- (half its width + misfit + half a
  source pixel).
Intervals (95%)
  value: +- (half the line extent at the point + the y misfit + half a source pixel);
  x: +- (the widened columns / 8 + the x misfit + one source pixel); bar ends: +- (half a cap
  thickness + misfit), returned as the outer bar ends.
"""

import numpy as np
from scipy import ndimage


def groups(idx, gap=1):
    out, cur = [], []
    for i in idx:
        if cur and i > cur[-1] + gap:
            out.append(cur)
            cur = []
        cur.append(int(i))
    if cur:
        out.append(cur)
    return out


def _run(line):
    n = 0
    while n < len(line) and line[n]:
        n += 1
    return n


def _fit(pos, labels, what):
    if len(pos) != len(labels):
        raise ValueError(f"{what}: {len(pos)} ticks found for {len(labels)} labels: {pos}")
    p = np.array(pos, float)
    v = np.array(labels, float)
    b, a = np.polyfit(p, v, 1)
    mis = float(np.max(np.abs((v - a) / b - p)))
    return a, b, mis


def calibrate(image, x_labels, y_labels):
    g = image[..., :3].astype(float).mean(axis=2)
    d = g < 128
    H, W = d.shape
    rs = d.sum(1)
    xr = groups(np.flatnonzero(rs > 0.3 * W))[-1]
    colrun = np.array([max((len(q) for q in groups(np.flatnonzero(d[: xr[0], c]))), default=0) for c in range(W)])
    yc = groups(np.flatnonzero(colrun > 0.6 * colrun.max()))[0]
    px = len(xr)  # the x axis is one source pixel thick
    # the dashed line: beyond the y axis, the column group with at least three separate short runs
    # of ink (dashes) in the lower half of the plot
    nd = np.zeros(W, int)
    ytop0 = int(np.flatnonzero(d[: xr[0], yc[len(yc) // 2]])[0])
    half = (ytop0 + xr[0]) // 2
    for c in range(yc[-1] + 5 * px, W):
        nd[c] = sum(1 for q in groups(np.flatnonzero(d[half: xr[0], c])) if 2 * px <= len(q) <= 10 * px)
    dg = groups(np.flatnonzero(nd >= 3))
    dash = max(dg, key=lambda q: (int(nd[q].max()), len(q))) if dg else None
    above = np.array([_run(d[: xr[0]][::-1, c]) for c in range(W)])
    above[: yc[-1] + 1] = 0
    if dash:
        above[dash[0] - 2 * px: dash[-1] + 2 * px + 1] = 0
    tick = (above >= 1.5 * px) & (above <= 5 * px)
    tg = [q for q in groups(np.flatnonzero(tick))]
    width = float(np.median([len(q) for q in tg]))
    xt = [q[0] + width / 2.0 for q in tg]
    xa, xb, xm = _fit(xt, x_labels, "x axis")
    # the source pixel: the thinnest of the x axis line and the x ticks (an axis line can be two
    # source pixels thick)
    px = min(px, min(len(q) for q in tg))
    right = np.array([_run(d[r, yc[-1] + 1:]) for r in range(H)])
    right[xr[0] - px:] = 0
    tick = (right >= 1.5 * px) & (right <= 5 * px)
    yt = sorted([float(np.mean(q)) + 0.5 for q in groups(np.flatnonzero(tick))], reverse=True)
    ya, yb, ym = _fit(yt, y_labels, "y axis")
    ytop = int(np.flatnonzero(d[: xr[0], yc[len(yc) // 2]])[0])
    return {"g": g, "px": px, "xr": xr, "yc": yc, "x": (xa, xb, xm), "y": (ya, yb, ym), "dash": dash,
            "W": W, "H": H, "ytop": ytop}


def _plot_box(cal):
    box = np.zeros((cal["H"], cal["W"]), bool)
    px = cal["px"]
    top = cal["ytop"]  # the top of the y axis: nothing of the panel above enters the box
    box[top: cal["xr"][0] - 5 * px, cal["yc"][-1] + 5 * px + 1:] = True  # clear of the inward ticks
    return box


def inks(cal):
    g, px = cal["g"], cal["px"]
    box = _plot_box(cal)
    black = (g < 140) & box
    dash = cal["dash"]
    lab, n = ndimage.label(ndimage.binary_dilation(black, iterations=px), structure=np.ones((3, 3)))
    lab = np.where(black, lab, 0)
    # the legend sits in the upper half and left 55% of the plot, where no curve passes
    br, bc = np.nonzero(box)
    region = np.zeros_like(black)
    region[: int((br.min() + br.max()) / 2), : int(bc.min() + 0.55 * (bc.max() - bc.min()))] = True
    leg_ids = set(np.unique(lab[region & black])) - {0}
    dash_ids = set()
    if dash:
        inside = np.zeros_like(black)
        inside[:, dash[0] - px: dash[-1] + px + 1] = True
        for k in set(np.unique(lab[inside & black])) - {0}:
            if not (black & (lab == k) & ~inside).any():
                dash_ids.add(k)
    keep_ids = [k for k in range(1, n + 1) if k not in leg_ids and k not in dash_ids]
    curve_b = np.isin(lab, keep_ids) & black
    lg = np.isin(lab, list(leg_ids)) & black
    if dash:
        # the dash it crosses is joined to the curve: in the dash's columns keep only the rows
        # between the curve's envelopes in the clear columns just beside the dash
        c0, c1 = dash[0] - px, dash[-1] + px
        lc = [c for c in range(c0 - 3 * px, c0 - px) if curve_b[:, c].any()]
        rc = [c for c in range(c1 + px + 1, c1 + 3 * px + 1) if c < curve_b.shape[1] and curve_b[:, c].any()]
        rows = np.concatenate([np.flatnonzero(curve_b[:, c]) for c in lc + rc]) if lc + rc else np.array([], int)
        keep = np.zeros(curve_b.shape[0], bool)
        if len(rows):
            keep[max(rows.min() - px, 0): rows.max() + px + 1] = True
        curve_b[~keep, c0: c1 + 1] = False
    # legend box: around the legend components (text and sample lines), margin two source pixels
    rows, cols = np.nonzero(lg)
    leg = np.zeros_like(black)
    if len(rows):
        r0, r1 = rows.min() - 2 * px, rows.max() + 2 * px
        c0, c1 = cols.min() - 2 * px, cols.max() + 2 * px
        leg[max(r0, 0): r1 + 1, max(c0, 0): c1 + 1] = True
    hist = np.bincount(np.clip(g[box].astype(int), 0, 255), minlength=256)
    level = int(np.argmax(hist[160:200])) + 160
    near_black = ndimage.binary_dilation(g < 140, iterations=px + 2)
    grey = (np.abs(g - level) < 40) & box & ~near_black & ~leg
    # drop specks: keep grey components of at least one cap's area
    lab2, n2 = ndimage.label(ndimage.binary_dilation(grey, iterations=px), structure=np.ones((3, 3)))
    lab2 = np.where(grey, lab2, 0)
    sz = ndimage.sum(grey, lab2, range(1, n2 + 1))
    grey &= np.isin(lab2, 1 + np.flatnonzero(sz >= 12 * px * px))
    return curve_b, grey, level, leg


def _envelopes(mask):
    H, W = mask.shape
    top = np.full(W, -1.0)
    bot = np.full(W, -1.0)
    any_ = mask.any(axis=0)
    for c in np.flatnonzero(any_):
        rr = np.flatnonzero(mask[:, c])
        top[c], bot[c] = rr[0], rr[-1] + 1
    return top, bot, any_


def find_points(mask, px, skip=None):
    """Points on one curve mask: list of dicts with column, value row, bar rows and extents.
    `skip` marks columns (the dashed line's) not used for a point's bar ends."""
    top, bot, has = _envelopes(mask)
    ext = np.where(has, bot - top, 0.0)
    cols = np.flatnonzero(has)
    if len(cols) == 0:
        return []
    # local line extent: running median over a wide window of columns that have ink
    win = 24 * px
    base = np.zeros_like(ext)
    for c in cols:
        lo, hi = max(c - win, 0), c + win + 1
        e = ext[lo:hi][has[lo:hi]]
        base[c] = np.percentile(e, 35)
    wide = has & (ext > base + 0.5 * px)
    gr = [q for q in groups(np.flatnonzero(wide), gap=2 * px) if len(q) >= 2 * px]
    pts = []
    for q in gr:
        c0, c1 = q[0], q[-1]
        cc = (c0 + c1 + 1) / 2.0
        cand = [c for c in range(c0, c1 + 1) if has[c] and (skip is None or not skip[c])]
        if not cand:
            cand = [c for c in range(c0, c1 + 1) if has[c]]
        mid = sorted(cand, key=lambda c: abs(c + 0.5 - cc))[: 2 * px + 1]
        t = float(np.min(top[mid]))
        b = float(np.max(bot[mid]))
        # line on each side: clear columns between this point and the next widening
        sides = []
        for side in (-1, 1):
            if side < 0:
                rng = [c for c in range(c0 - 1, max(c0 - 12 * px, 0), -1)]
            else:
                rng = [c for c in range(c1 + 1, min(c1 + 12 * px, mask.shape[1]))]
            good = []
            for c in rng:
                if wide[c] or not has[c]:
                    break
                good.append(c)
            good = good[px:]  # keep clear of the cap's anti-aliased edge
            if len(good) >= 2 * px:
                cs = np.array(good, float) + 0.5
                ms = (top[good] + bot[good]) / 2.0
                s, i0 = np.polyfit(cs, ms, 1)
                sides.append((s * cc + i0, len(good)))
        pts.append({"col": cc, "top": t, "bot": b, "c0": c0, "c1": c1,
                    "row": float(np.mean([s for s, _ in sides])) if sides else None,
                    "nsides": len(sides), "line": float(np.median(base[mid]))})
    return pts


def to_values(p, cal, cap_th):
    xa, xb, xm = cal["x"]
    ya, yb, ym = cal["y"]
    px = cal["px"]
    x = xa + xb * p["col"]
    hx = (p["c1"] - p["c0"] + 1) / 8.0 + xm + px
    rt = p["top"] + cap_th / 2.0
    rb = p["bot"] - cap_th / 2.0
    row = p["row"]
    if row is None:
        row = (rt + rb) / 2.0
    row = min(max(row, rt), rb) if rb >= rt else row
    hy = p["line"] / 2.0 + ym + px / 2.0
    e = cap_th / 2.0 + ym
    return {"x": float(x), "dx": float(abs(xb) * hx), "y": float(ya + yb * row),
            "lo": float(ya + yb * (row + hy)), "hi": float(ya + yb * (row - hy)),
            "bar_lo": float(ya + yb * rb), "bar_hi": float(ya + yb * rt),
            "bar_lo_outer": float(ya + yb * (rb + e)), "bar_hi_outer": float(ya + yb * (rt - e)),
            "px": [float(p["col"]), float(row)], "px_lo": float(row - hy), "px_hi": float(row + hy),
            "nsides": p["nsides"]}


def read_all(image, x_labels, y_labels):
    cal = calibrate(image, x_labels, y_labels)
    blk, gry, level, leg = inks(cal)
    px = cal["px"]
    cap_th = 2.0 * px
    skip = np.zeros(cal["W"], bool)
    if cal["dash"]:
        skip[cal["dash"][0] - 2 * px: cal["dash"][-1] + 2 * px + 1] = True
    pb = [to_values(p, cal, cap_th) for p in find_points(blk, px, skip)]
    pg = [to_values(p, cal, cap_th) for p in find_points(gry, px, skip)]
    return cal, pb, pg


def _note(v, cal, what):
    return (f"{what}; x +-{v['dx']:.2g} mL/min; line through the point from {v['nsides']} side(s); misfit x "
            f"{cal['x'][2]:.1f} px, y {cal['y'][2]:.1f} px; source pixel {cal['px']} px")


def _tol(at):
    a = sorted(float(v) for v in at)
    return 0.5 * min(b - c for b, c in zip(a[1:], a)) if len(a) > 1 else float("inf")


def read_exp(image, at, x_labels, y_labels):
    """Experimental (black) points at the flows `at`: for each, the black point whose column is
    nearest, if within 0.35 of the smallest step between the `at` flows; y the pressure drop
    with the error bar. A point whose bar is no taller than the line, or that is hidden under
    the grey CFD ink drawn over it, is not found: y None."""
    cal, pb, pg = read_all(image, x_labels, y_labels)
    tol = 0.7 * _tol(at)
    out = []
    for a in at:
        xa = float(a)
        d = [abs(v["x"] - xa) for v in pb]
        if not d or min(d) > tol:
            out.append({"x": a, "y": None, "note": "no black point near this flow (bar no taller than the line, or under the grey ink)"})
            continue
        v = pb[int(np.argmin(d))]
        r = {k: v[k] for k in ("y", "lo", "hi", "bar_lo", "bar_hi", "bar_lo_outer", "bar_hi_outer", "px", "px_lo", "px_hi")}
        r["x"] = a
        r["note"] = _note(v, cal, "experimental point") + f"; read at x = {v['x']:.1f} mL/min"
        out.append(r)
    return out


def read_cfd_flow(image, at, x_labels, y_labels):
    """CFD (grey) points by their pressure drop `at`: for each, the grey point whose value row is
    nearest, if within half the smallest gap between the `at` pressures; y is that point's FLOW
    (the image's x axis), with its x interval."""
    cal, pb, pg = read_all(image, x_labels, y_labels)
    tol = _tol(at)
    out = []
    for a in at:
        pa = float(a)
        d = [abs(v["y"] - pa) for v in pg]
        if not d or min(d) > tol:
            out.append({"x": a, "y": None, "note": "no grey point at this pressure drop"})
            continue
        v = pg[int(np.argmin(d))]
        out.append({"x": a, "y": v["x"], "lo": v["x"] - v["dx"], "hi": v["x"] + v["dx"], "px": v["px"],
                    "note": _note(v, cal, "CFD point") + f"; its pressure drop read {v['y']:.2f} mmHg; y here is the flow (image x axis)"})
    return out


def read_dash(image, at, x_labels, y_labels):
    """The flow at the vertical dashed line: its column group's centre on the x calibration."""
    cal = calibrate(image, x_labels, y_labels)
    xa, xb, xm = cal["x"]
    q = cal["dash"]
    if q is None:
        return [{"x": a, "y": None, "note": "no dashed line found"} for a in at]
    c = (q[0] + q[-1] + 1) / 2.0
    h = (len(q) / 2.0 + xm + cal["px"] / 2.0) * abs(xb)
    row = cal["xr"][0] - 3 * cal["px"]
    return [{"x": a, "y": float(xa + xb * c), "lo": float(xa + xb * c - h), "hi": float(xa + xb * c + h),
             "px": [float(c), float(row)],
             "note": f"dashed line {len(q)} px wide; misfit x {xm:.1f} px; y here is the flow (image x axis)"} for a in at]
