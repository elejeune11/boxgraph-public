"""Shared reading code for the computed voltage traces and the parameter map of Morris & Lecar (1981).

Everything comes from the image:
- ink: grey < INK (the scans have a light grey paper and black lines);
- the y axis is the column holding the longest vertical ink run in the left part of the crop, taken
  with its full width (neighbouring columns with a run at least half as long); the x axis is the
  row with the most ink right of the y axis within 60 px of the y axis's lower end;
- ticks are short ink segments beside an axis line, on the side(s) given by the caller ("left",
  "right", "both" for the y axis; "below", "above", "both" for the x axis). Their centres are kept
  when they form a regular chain (equal spacing within 15%). The axis lines themselves carry the
  values printed at the corner of the plot (the time origin under the y axis, the lowest label at
  the x axis); a tick k spacings from its axis line has that value plus k steps, the step being what
  the printed labels show. The maps pixel -> value are straight-line fits through the axis lines and
  the ticks; their misfit is reported and widens every interval;
- curve ink is the ink inside the plot box (right of the y axis and its ticks, above the x axis and
  its ticks), split into connected components. A component counts as a solid curve when it spans
  more than `solid_w` of the box width; as a dash when it is smaller but not a letter (letters are
  left out by restricting the rows read to `vrange`, in axis units, when the caller gives it);
- a value at x is the centre of one run of the chosen ink in that column (+-1 column). Which run is
  given by the caller: its index from the top when the column has exactly `n` runs. A run taller
  than 6 line widths is a near-vertical stroke and is not read. Interval: |run - line width|/2 +
  1.5 px, plus the y calibration misfit, plus the local slope times the x calibration misfit.
"""

import numpy as np
from scipy import ndimage

INK = 140


def _runs(v):
    d = np.diff(np.concatenate([[0], np.asarray(v, int), [0]]))
    return list(zip(np.flatnonzero(d == 1).tolist(), np.flatnonzero(d == -1).tolist()))


def ink_mask(image):
    g = image[..., :3].astype(float).mean(axis=2)
    return g < INK


def _longest(ink, axis, lo, hi):
    """Longest run along `axis` (0: vertical runs in columns, 1: horizontal runs in rows) for
    lines lo..hi. Returns (length, line, start, stop)."""
    best = (0, None, None, None)
    for k in range(lo, hi):
        v = ink[:, k] if axis == 0 else ink[k, :]
        for a, b in _runs(v):
            if b - a > best[0]:
                best = (b - a, k, a, b)
    return best


def _chain(cands, n):
    """The longest regularly spaced chain among sorted candidate centres."""
    cands = sorted(cands)
    if len(cands) < 2:
        return cands
    best = []
    for i in range(len(cands)):
        for j in range(i + 1, len(cands)):
            d = cands[j] - cands[i]
            if d < 8:
                continue
            ch = [cands[i], cands[j]]
            while True:
                nxt = [c for c in cands if abs(c - (ch[-1] + d)) < 0.15 * d]
                if not nxt:
                    break
                ch.append(min(nxt, key=lambda c: abs(c - (ch[-1] + d))))
            if len(ch) > len(best) or (len(ch) == len(best) and len(ch) and ch[0] < best[0]):
                best = ch
    return best


def calibrate(image, xticks, yticks, yside="both", xside="both", tick_len=None):
    """xticks: (x value printed at the y axis line, x step between ticks); yticks: (y value printed
    at the x axis line, y step between ticks, upward)."""
    ink = ink_mask(image)
    H, W = ink.shape
    L, ycol, ya, yb = _longest(ink, 0, 0, int(0.45 * W))
    ycols = [c for c in range(max(ycol - 40, 0), min(ycol + 40, W))
             if any(b - a > 0.5 * L for a, b in _runs(ink[:, c]))]
    yc0, yc1 = min(ycols), max(ycols)
    # the axis line may be broken in the scan: merge its runs across gaps of up to 40 px
    segs = _runs(ink[:, yc0:yc1 + 1].any(axis=1))
    merged = []
    for a, b in segs:
        if merged and a - merged[-1][1] <= 40:
            merged[-1] = (merged[-1][0], b)
        else:
            merged.append((a, b))
    ya, yb = next((a, b) for a, b in merged if a <= ya and b >= yb)
    # the x axis meets the bottom of the y axis: the row near there with the most ink right of it
    lo_r, hi_r = max((ya + yb) // 2, 0), min(yb + 60, H)
    counts = ink[lo_r:hi_r, yc1 + 1:].sum(axis=1)
    xrow = lo_r + int(np.argmax(counts))
    xrows = [r for r in range(lo_r, hi_r) if counts[r - lo_r] > 0.6 * counts.max()]
    xrows = [r for r in xrows if abs(r - xrow) < 30]
    if len(xrows) > 2.5 * (yc1 - yc0 + 1):  # a slightly skewed line spreads over many rows
        xrows = [r for r in xrows if counts[r - lo_r] > 0.85 * counts.max()]
    xr0, xr1 = min(xrows), max(xrows)
    xa, xb = yc1 + 1, yc1 + 1 + int(np.flatnonzero(ink[xr0:xr1 + 1, yc1 + 1:].any(axis=0)).max())
    lw = max(yc1 - yc0 + 1, 2)
    tl = tick_len or int(round(1.5 * lw))
    off = 2
    # ticks: lines (rows for the y axis, columns for the x axis) with ink in more than 30% of a band
    # of `tl` pixels beside the axis line, starting `off` pixels from its edge
    def band(lo, hi, axis):
        if axis == 0:
            lo, hi = max(lo, 0), min(hi, W)
            return ink[:, lo:hi].sum(axis=1) > 0.3 * (hi - lo)
        lo, hi = max(lo, 0), min(hi, H)
        return ink[lo:hi, :].sum(axis=0) > 0.3 * (hi - lo)
    left = band(yc0 - off - tl, yc0 - off, 0)
    right = band(yc1 + 1 + off, yc1 + 1 + off + tl, 0)
    sel = {"left": left, "right": right, "both": left & right}[yside]
    sel[xr0 - off:] = False
    ycands = [(a + b - 1) / 2.0 for a, b in _runs(sel) if b - a < 3 * lw]
    ych = _chain(ycands, 0)
    below = band(xr1 + 1 + off, xr1 + 1 + off + tl, 1)
    above = band(xr0 - off - tl, xr0 - off, 1)
    selx = {"below": below, "above": above, "both": below & above}[xside]
    selx[: yc1 + off] = False
    xcands = [(a + b - 1) / 2.0 for a, b in _runs(selx) if b - a < 3 * lw]
    xch = _chain(xcands, 0)
    # values: the axis lines carry the labelled values at the corner (xticks[0]: x at the y axis;
    # yticks[0]: y at the x axis); a tick k spacings from its axis line is that value + k * step
    ycen, xcen = (yc0 + yc1) / 2.0, (xr0 + xr1) / 2.0
    if len(ych) < 3 or len(xch) < 3:
        raise RuntimeError(f"tick chains too short: y {ych} from {ycands}; x {xch} from {xcands}; "
                           f"y axis cols {yc0}-{yc1} rows {ya}-{yb}; x axis rows {xr0}-{xr1}")
    dy = float(np.median(np.diff(ych)))
    dx = float(np.median(np.diff(xch)))
    yv = [yticks[0] + yticks[1] * round((xcen - p) / dy) for p in ych]
    xv = [xticks[0] + xticks[1] * round((p - ycen) / dx) for p in xch]
    xch, xticks = [ycen] + list(xch), [xticks[0]] + xv
    ych, yticks = list(ych) + [xcen], yv + [yticks[0]]
    xs, xi = np.polyfit(xch, xticks, 1)
    ys, yi = np.polyfit(ych, yticks, 1)
    xmis = float(np.max(np.abs(np.array(xticks) - (xi + xs * np.array(xch))) / abs(xs)))
    ymis = float(np.max(np.abs(np.array(yticks) - (yi + ys * np.array(ych))) / abs(ys)))
    sides_y = {"left": 0, "right": 1, "both": 1}[yside]
    sides_x = {"below": 0, "above": 1, "both": 1}[xside]
    # top of the box: the top of the y axis line, or a tick spacing above the highest tick if the
    # line is broken lower down
    top = max(min(ya, int(min(ych[:-1])) - int(dy)), 0)
    box = (yc1 + 1 + off + sides_y * tl, top, xb, xr0 - off - sides_x * tl)  # c0, r0, c1, r1
    return dict(ink=ink, xs=xs, xi=xi, ys=ys, yi=yi, xmis=max(xmis, 0.5), ymis=max(ymis, 0.5),
                lw=lw, box=box, axis_col=(yc0, yc1), axis_row=(xr0, xr1), tl=tl)


def curve_masks(cal, solid_w=0.25):
    ink = cal["ink"]
    c0, r0, c1, r1 = cal["box"]
    m = np.zeros_like(ink)
    m[r0:r1, c0:c1] = ink[r0:r1, c0:c1]
    lab, n = ndimage.label(m, structure=np.ones((3, 3)))
    solid = np.zeros_like(m)
    dash = np.zeros_like(m)
    for i, sl in enumerate(ndimage.find_objects(lab), start=1):
        w = sl[1].stop - sl[1].start
        if w > solid_w * (c1 - c0):
            solid |= lab == i
        elif (sl[0].stop - sl[0].start) * w > 4 * cal["lw"] ** 2:
            dash |= lab == i
    return solid, dash


def col_runs(m, c, rows=None):
    v = m[:, max(c - 1, 0): c + 2].any(axis=1)
    if rows is not None:
        v = v.copy()
        v[: max(rows[0], 0)] = False
        v[max(rows[1], 0):] = False
    return _runs(v)


def line_width(m, cal):
    c0, r0, c1, r1 = cal["box"]
    hs = []
    for c in range(c0 + 5, c1 - 5, 7):
        rr = col_runs(m, c)
        for a, b in rr:
            if b - a < 6 * cal["lw"]:
                hs.append(b - a)
    return float(np.median(hs)) if hs else float(cal["lw"])


def track(m, cal, start_value, lw, c_from=None):
    """Follow one line from left to right through the mask m: start at the run nearest
    `start_value` in the first column holding ink, then in each column keep the run that overlaps
    the previous one (widened by a line width) and is nearest its predicted centre (previous centre
    plus the recent slope). Columns with no such run are gaps, bridged for up to 6 line widths by
    the prediction. Returns {column: (start, stop, n_overlapping)}."""
    c0, r0, c1, r1 = cal["box"]
    start_row = (start_value - cal["yi"]) / cal["ys"]
    col = c_from if c_from is not None else c0
    out = {}
    prev = None
    centres = []
    gap = 0
    for c in range(col, c1):
        rr = _runs(m[:, c])
        if not rr:
            if prev is not None:
                gap += 1
                if gap > 6 * lw:
                    break
            continue
        if prev is None:
            a, b = min(rr, key=lambda ab: abs((ab[0] + ab[1]) / 2.0 - start_row))
            prev = (a, b)
            out[c] = (a, b, 1)
            centres.append((c, (a + b - 1) / 2.0))
            continue
        slope = 0.0
        if len(centres) >= 2:
            k = [z for z in centres[-int(2 * lw):]]
            if len(k) >= 2 and k[-1][0] != k[0][0]:
                slope = (k[-1][1] - k[0][1]) / (k[-1][0] - k[0][0])
        pred = centres[-1][1] + slope * (c - centres[-1][0])
        pa, pb = prev
        widen = lw * (1 + gap) + abs(slope) * (1 + gap)
        cand = [(a, b) for a, b in rr if a <= pb + widen and b >= pa - widen]
        if not cand:
            gap += 1
            if gap > 6 * lw:
                break
            continue
        gap = 0
        a, b = min(cand, key=lambda ab: abs((ab[0] + ab[1] - 1) / 2.0 - pred))
        out[c] = (a, b, len(cand))
        prev = (a, b)
        centres.append((c, (a + b - 1) / 2.0))
    return out


def read_tracked(image, at, xticks, yticks, start_value, yside="both", xside="both", solid_w=0.25,
                 tick_len=None, kind="solid", c_from_value=None):
    """Read one solid line followed by `track`. A column is not read where the run is much taller
    than the line's own slope explains (another curve or a marker touches it there)."""
    cal = calibrate(image, xticks, yticks, yside, xside, tick_len)
    solid, dash = curve_masks(cal, solid_w)
    m = solid if kind == "solid" else (solid | dash)
    lw = line_width(solid, cal)
    c_from = None if c_from_value is None else int(round((c_from_value - cal["xi"]) / cal["xs"]))
    tr = track(m, cal, start_value, lw, c_from)
    c0, r0, c1, r1 = cal["box"]
    out = []
    for x in at:
        x = float(x)
        col = (x - cal["xi"]) / cal["xs"]
        c = int(round(col))
        if c not in tr:
            out.append({"x": x, "y": None, "note": "line not followed to this column"})
            continue
        a, b, ncand = tr[c]
        cen = [((tr[k][0] + tr[k][1] - 1) / 2.0) for k in (c - 4, c + 4) if k in tr]
        slope = abs(cen[1] - cen[0]) / 8.0 if len(cen) == 2 else 0.0
        expect = lw * float(np.hypot(1.0, slope)) + slope  # a line of width lw and this slope, one column
        if (b - a) > 1.4 * expect + lw:
            out.append({"x": x, "y": None, "note": f"run {b - a} px, line with its slope ~{expect:.0f} px: something touches the line"})
            continue
        if ncand > 1:
            out.append({"x": x, "y": None, "note": f"{ncand} runs overlap the followed line here"})
            continue
        row = (a + b - 1) / 2.0
        e = abs(expect - (b - a)) / 2.0 + 1.5 + cal["ymis"] + slope * cal["xmis"]
        y = cal["yi"] + cal["ys"] * row
        lo, hi = sorted((cal["yi"] + cal["ys"] * (row + e), cal["yi"] + cal["ys"] * (row - e)))
        out.append({"x": x, "y": float(y), "lo": float(lo), "hi": float(hi), "px": [col, row],
                    "px_lo": row - e, "px_hi": row + e,
                    "note": f"followed line; run {b - a} px; line {lw:.0f} px; slope {slope:.2f} px/px; "
                            f"misfit x {cal['xmis']:.1f} px, y {cal['ymis']:.1f} px"})
    return out


def read_other(image, at, xticks, yticks, start_value, vrange, yside="both", xside="both", solid_w=0.25,
               min_run=None):
    """Read the second curve of a panel of two: follow the solid line with `track`, erase its runs
    (widened by half a line width), and read the one remaining run of ink in each column within
    `vrange` (axis units). Columns with no run or more than one are not read; runs shorter than
    `min_run` px (specks) are ignored."""
    cal = calibrate(image, xticks, yticks, yside, xside, None)
    solid, _ = curve_masks(cal, solid_w)
    lw = line_width(solid, cal)
    tr = track(solid, cal, start_value, lw)
    c0, r0, c1, r1 = cal["box"]
    rest = np.zeros_like(cal["ink"])
    rest[r0:r1, c0:c1] = cal["ink"][r0:r1, c0:c1]
    h = int(round(lw / 2))
    for c, (a, b, _) in tr.items():
        for cc in (c - 1, c, c + 1):
            if c0 <= cc < c1:
                rest[max(a - h, 0): b + h, cc] = False
    ra = (vrange[1] - cal["yi"]) / cal["ys"]
    rb = (vrange[0] - cal["yi"]) / cal["ys"]
    rows = (int(min(ra, rb)), int(max(ra, rb)) + 1)
    mr = min_run if min_run is not None else max(int(lw // 2), 2)
    out = []
    for x in at:
        x = float(x)
        col = (x - cal["xi"]) / cal["xs"]
        c = int(round(col))
        if c < c0 or c >= c1:
            out.append({"x": x, "y": None, "note": "outside the plot box"})
            continue
        rr = [(a, b) for a, b in col_runs(rest, c, rows) if b - a >= mr]
        if len(rr) != 1:
            out.append({"x": x, "y": None, "note": f"{len(rr)} runs of the second curve in the column (a gap between dashes, or overlap)"})
            continue
        a, b = rr[0]
        if b - a > 6 * lw:
            out.append({"x": x, "y": None, "note": f"run {b - a} px: a near-vertical stroke"})
            continue
        row = (a + b - 1) / 2.0
        nb = []
        for kk in (c - 6, c + 6):
            r2 = [(p, q) for p, q in col_runs(rest, kk, rows) if q - p >= mr]
            if r2:
                nb.append(min(((p + q - 1) / 2.0 for p, q in r2), key=lambda z: abs(z - row)))
        slope = abs(nb[1] - nb[0]) / 12.0 if len(nb) == 2 else 0.0
        e = abs(lw - (b - a)) / 2.0 + 1.5 + cal["ymis"] + slope * cal["xmis"]
        y = cal["yi"] + cal["ys"] * row
        lo, hi = sorted((cal["yi"] + cal["ys"] * (row + e), cal["yi"] + cal["ys"] * (row - e)))
        out.append({"x": x, "y": float(y), "lo": float(lo), "hi": float(hi), "px": [col, row],
                    "px_lo": row - e, "px_hi": row + e,
                    "note": f"second curve; run {b - a} px; line {lw:.0f} px; misfit x {cal['xmis']:.1f} px, y {cal['ymis']:.1f} px"})
    return out


def read_runs(image, at, xticks, yticks, pick, kind="solid", n=None, vrange=None, yside="both",
              xside="both", solid_w=0.25, tick_len=None):
    """Read one curve. pick: index from the top (0) or from the bottom (-1) of the runs of the chosen
    ink in a column; n: the number of runs a column must have to be read (None: any number >= 1)."""
    cal = calibrate(image, xticks, yticks, yside, xside, tick_len)
    solid, dash = curve_masks(cal, solid_w)
    m = solid if kind == "solid" else dash
    lw = line_width(solid, cal)
    rows = None
    if vrange is not None:
        ra = (vrange[1] - cal["yi"]) / cal["ys"]
        rb = (vrange[0] - cal["yi"]) / cal["ys"]
        rows = (int(min(ra, rb)), int(max(ra, rb)) + 1)
    c0, r0, c1, r1 = cal["box"]
    out = []
    for x in at:
        x = float(x)
        col = (x - cal["xi"]) / cal["xs"]
        c = int(round(col))
        if c < c0 or c > c1:
            out.append({"x": x, "y": None, "note": "outside the plot box"})
            continue
        rr = col_runs(m, c, rows)
        if not rr or (n is not None and len(rr) != n):
            out.append({"x": x, "y": None, "note": f"{len(rr)} runs of {kind} ink in the column, {n} needed"})
            continue
        if pick >= len(rr) or -pick > len(rr):
            out.append({"x": x, "y": None, "note": f"only {len(rr)} runs"})
            continue
        a, b = rr[pick]
        if b - a > 6 * lw:
            out.append({"x": x, "y": None, "note": f"run {b - a} px: a near-vertical stroke"})
            continue
        row = (a + b - 1) / 2.0
        nb = []
        for kk in (c - 6, c + 6):
            r2 = col_runs(m, kk, rows)
            if r2:
                nb.append(min(((p + q - 1) / 2.0 for p, q in r2), key=lambda z: abs(z - row)))
        slope = abs(nb[1] - nb[0]) / 12.0 if len(nb) == 2 else 0.0
        e = abs(lw - (b - a)) / 2.0 + 1.5 + cal["ymis"] + slope * cal["xmis"]
        y = cal["yi"] + cal["ys"] * row
        lo, hi = sorted((cal["yi"] + cal["ys"] * (row + e), cal["yi"] + cal["ys"] * (row - e)))
        out.append({"x": x, "y": float(y), "lo": float(lo), "hi": float(hi), "px": [col, row],
                    "px_lo": row - e, "px_hi": row + e,
                    "note": f"run {b - a} px of {len(rr)}; line {lw:.0f} px; {abs(cal['ys']):.4f} units/px; "
                            f"misfit x {cal['xmis']:.1f} px, y {cal['ymis']:.1f} px"})
    return out
