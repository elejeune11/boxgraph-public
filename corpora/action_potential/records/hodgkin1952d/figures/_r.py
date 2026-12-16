"""Curve following for the line drawings of Hodgkin & Huxley (1952d), used with _hh.py.

A curve is followed between two columns by dynamic programming over the ink runs of each column
(boxgraph.digitize._column_center): the chosen path starts at the run nearest a seed row in the
first column and minimizes the sum of
- the jumps |row change - the slope of the previous step x columns| (a smoothness cost),
- a cost for each column skipped (where a marker was erased or the line is broken),
- a cost for runs thicker than the drawn line (markers, lettering, other curves merged with it).
Where the path skips a column, the value is interpolated between its neighbours and the interval
widened to the rows they span. The value at x is the centre of the run in the column of x; its 95%
interval is the run half-height + 0.5 px + |slope| x x-misfit + y-misfit (the calibration
misfits from _hh.calibrate). A run more than twice the line thickness is reported with its
whole extent as interval and a note.
"""
from __future__ import annotations

import math

import numpy as np

from boxgraph import digitize as D


def runs_by_column(mask, c0, c1, rmin=0, rmax=None):
    out = {}
    rmax = mask.shape[0] if rmax is None else rmax
    for c in range(c0, c1 + 1):
        rr = [r for r in D._column_center(mask[rmin:rmax], c)]
        out[c] = [(a + rmin, b) for a, b in rr]
    return out


def dp_trace(mask, c0, c1, seed_row, line_half=None, skip_cost=1.5, thick_cost=3.0, max_skip=200,
             max_jump=60.0, rmin=0, rmax=None, direction=1):
    """Path column -> (centre, half) from column c0 (seed) to c1."""
    step = 1 if c1 >= c0 else -1
    cols = list(range(c0, c1 + step, step))
    R = runs_by_column(mask, min(c0, c1), max(c0, c1), rmin, rmax)
    first = R[c0]
    if not first:
        for dc in (1, 2, 3, 4, 5, 6):
            if R.get(c0 + step * dc):
                cols = cols[dc:]
                first = R[c0 + step * dc]
                break
    if not first:
        return {}
    s = min(first, key=lambda r: abs(r[0] - seed_row))
    if line_half is None:
        halves = sorted(h for c in cols for (_, h) in R[c])
        line_half = halves[len(halves) // 4] if halves else 2.0
    # states: (col_index, run_index) -> (cost, prev_state, slope)
    best = {(0, 0): (0.0, None, 0.0)}
    cand = {0: [s]}
    for i in range(1, len(cols)):
        cand[i] = R[cols[i]]
        for j, (y, h) in enumerate(cand[i]):
            bc, bp, bs = math.inf, None, 0.0
            for k in range(max(0, i - max_skip), i):
                for jj, (y0, h0) in enumerate(cand[k]):
                    st = best.get((k, jj))
                    if st is None:
                        continue
                    dk = i - k
                    pred = y0 + st[2] * dk
                    jump = abs(y - pred)
                    if jump > max_jump + 2 * dk:
                        continue
                    cost = st[0] + jump + skip_cost * (dk - 1) + thick_cost * max(0.0, h - 2.5 * line_half)
                    if cost < bc:
                        bc, bp, bs = cost, (k, jj), (y - y0) / dk
            if bp is not None:
                # damp the slope memory
                ps = best[bp][2]
                best[(i, j)] = (bc, bp, 0.5 * bs + 0.5 * ps if i > 1 else bs)
    # end: the reachable state with the largest column index, least cost
    endi = max(i for (i, j) in best)
    endst = min(((i, j) for (i, j) in best if i == endi), key=lambda s_: best[s_][0])
    path = {}
    st = endst
    while st is not None:
        i, j = st
        path[cols[i]] = cand[i][j]
        st = best[st][1]
    hs = sorted(h for _, h in path.values())
    if hs:
        line_half = hs[len(hs) // 2]   # the thickness of the followed line itself (median run)
    return path, line_half


def read_path(cal, path, line_half, at, note=""):
    cols = sorted(path)
    out = []
    for xv in at:
        pc = cal.x.to_pixel(xv)
        col = int(math.floor(pc))
        if not cols or col < cols[0] - 2 or col > cols[-1] + 2:
            out.append({"x": xv, "y": None, "note": "outside the followed stretch of the curve"})
            continue
        nt = [note] if note else []
        if col in path:
            centre, half = path[col]
        else:
            left = max([c for c in cols if c <= col], default=None)
            right = min([c for c in cols if c >= col], default=None)
            if left is None or right is None:
                c2 = left if right is None else right
                centre, half = path[c2]
            else:
                a, b = path[left], path[right]
                w = (col - left) / (right - left) if right != left else 0
                centre = a[0] + w * (b[0] - a[0])
                half = abs(b[0] - a[0]) / 2 + max(a[1], b[1])
                nt.append("line hidden here (marker or crossing); interpolated between columns %d and %d" % (left, right))
        l = path.get(col - 4) or path.get(col - 3)
        r = path.get(col + 4) or path.get(col + 3)
        slope = abs((r[0] - l[0]) / 8) if (l and r) else 0.0
        if half > 2.5 * line_half:
            nt.append("run thicker than the line (merged with a marker, label or other curve); interval is the whole run")
        h = half + 0.5 + slope * (abs(pc - col - 0.5) + cal.xmis) + cal.ymis
        y = cal.y.to_value(centre)
        a, c = cal.y.to_value(centre - h), cal.y.to_value(centre + h)
        out.append({"x": xv, "y": y, "lo": min(a, c), "hi": max(a, c), "px": [pc, centre],
                    "px_lo": centre - h, "px_hi": centre + h, "note": "; ".join(nt)})
    return out


def smooth_read(cal, path, line_half, at, window=100, note=""):
    """Read a followed path through a local quadratic fitted to its clean columns.

    Clean columns are those whose run is no thicker than 2x the line (markers, labels and
    crossings excluded). Within +-window columns of x a quadratic is fitted and columns
    farther than 2.5 line half-heights from it dropped, repeatedly (marker outlines that the path
    touched). The value is the fit at x; the 95% interval is the line half-height + 2x the rms
    residual + 0.5 px + |slope| x x-misfit + y-misfit, widened by the gap if the nearest clean
    column is more than 10 px away. Fewer than 8 clean columns in the window: not read."""
    cols = np.array(sorted(c for c in path if path[c][1] <= 2.0 * line_half), float)
    rows = np.array([path[int(c)][0] for c in cols], float)
    out = []
    for xv in at:
        pc = cal.x.to_pixel(xv)
        sel = np.abs(cols - pc) <= window
        if sel.sum() < 8 or not (cols[sel].min() <= pc + 10 and cols[sel].max() >= pc - 10) and \
                np.min(np.abs(cols[sel] - pc)) > 30:
            out.append({"x": xv, "y": None, "note": "too few clean columns of the line near this x (hidden by markers, crossing or outside the followed stretch)"})
            continue
        cc, rr = cols[sel], rows[sel]
        keep = np.ones(len(cc), bool)
        for _ in range(5):
            if keep.sum() < 8:
                break
            co = np.polyfit(cc[keep] - pc, rr[keep], 2)
            res = rr - np.polyval(co, cc - pc)
            new = np.abs(res) <= 2.5 * line_half + 0.5
            if (new == keep).all():
                break
            keep = new
        if keep.sum() < 8:
            out.append({"x": xv, "y": None, "note": "the line near this x does not follow one smooth curve"})
            continue
        co = np.polyfit(cc[keep] - pc, rr[keep], 2)
        res = rr[keep] - np.polyval(co, cc[keep] - pc)
        centre = float(co[2])
        slope = abs(float(co[1]))
        gap = float(np.min(np.abs(cc[keep] - pc)))
        h = line_half + 2 * float(np.sqrt(np.mean(res ** 2))) + 0.5 + slope * cal.xmis + cal.ymis
        nt = [note] if note else []
        if gap > 10:
            h += slope * gap * 0.5 + 2.0
            nt.append("nearest clean column of the line %.0f px away; value from the local fit" % gap)
        y = cal.y.to_value(centre)
        a, c = cal.y.to_value(centre - h), cal.y.to_value(centre + h)
        out.append({"x": xv, "y": y, "lo": min(a, c), "hi": max(a, c), "px": [pc, centre],
                    "px_lo": centre - h, "px_hi": centre + h, "note": "; ".join(nt)})
    return out


def track(mask, c0, c1, seed_row, chunk=12, history=160, max_gap=500, tol=None, rmin=0, rmax=None):
    """Follow a line from (c0, seed_row) to c1 by prediction: in each chunk of columns the row is
    predicted by a quadratic (linear when short) through the accepted centres of the last
    `history` columns, and runs whose centre is within `tol` of the prediction and no thicker than
    2.5 line half-heights are accepted (one per column, the nearest). Markers (too thick), lettering
    and other curves (off the prediction) are passed over; the line may be hidden for up to
    `max_gap` columns. Returns column -> (centre, half) and the line half-height (median)."""
    step = 1 if c1 >= c0 else -1
    R = runs_by_column(mask, min(c0, c1) - 1, max(c0, c1) + 1, rmin, rmax)
    pts = []
    # start: runs near the seed in the first few columns
    c = c0
    while len(pts) < 8 and abs(c - c0) < 80:   # the first 8 columns with a run near the seed row
        rr = [r for r in R.get(c, []) if abs(r[0] - seed_row) <= 25]
        if rr:
            pts.append((c, *min(rr, key=lambda r: abs(r[0] - seed_row))))
        c += step
    if not pts:
        return {}, 2.0
    lh = float(np.median([p[2] for p in pts]))
    last = pts[-1][0]
    while (c - c1) * step <= 0 and abs(c - last) <= max_gap:
        recent = [p for p in pts if abs(p[0] - c) <= history]
        if len(recent) < 3:
            recent = pts[-3:]
        xs = np.array([p[0] for p in recent], float)
        ys = np.array([p[1] for p in recent], float)
        deg = 2 if (xs.max() - xs.min()) > 60 and len(xs) > 20 and abs(c - last) < 30 else (1 if len(xs) > 1 and xs.max() > xs.min() else 0)
        co = np.polyfit(xs - c, ys, deg)
        t = tol if tol is not None else max(3 * lh, 10.0)
        for cc in range(c, c + step * chunk, step):
            if (cc - c1) * step > 0:
                break
            pred = float(np.polyval(co, cc - c))
            rr = [r for r in R.get(cc, []) if abs(r[0] - pred) <= t + abs(cc - last) * 0.05 and r[1] <= max(2.5 * lh + 1, 9)]
            if rr:
                b = min(rr, key=lambda r: abs(r[0] - pred))
                pts.append((cc, b[0], b[1]))
                last = cc
        lh = float(np.median([p[2] for p in pts[-200:]]))
        c += step * chunk
    return {p[0]: (p[1], p[2]) for p in pts}, float(np.median([p[2] for p in pts]))


def trace_both(cal, mask, x_seed, y_seed, x_lo, x_hi, **kw):
    c = int(cal.x.to_pixel(x_seed))
    row = cal.y.to_pixel(y_seed)
    p1, lh1 = track(mask, c, int(cal.x.to_pixel(x_hi)), row, **kw)
    p2, lh2 = track(mask, c, int(cal.x.to_pixel(x_lo)), row, **kw)
    p1.update(p2)
    hs = sorted(h for _, h in p1.values())
    return p1, (hs[len(hs) // 2] if hs else min(lh1, lh2))


def follow(cal, mask, x_from, x_to, y_seed, at, note="", **kw):
    """Follow a curve from (x_from, y_seed) [axis values] to x_to and read it at `at`."""
    c0 = int(cal.x.to_pixel(x_from))
    c1 = int(cal.x.to_pixel(x_to))
    path, lh = dp_trace(mask, c0, c1, cal.y.to_pixel(y_seed), **kw)
    return read_path(cal, path, lh, at, note)


def follow_both(cal, mask, x_seed, y_seed, x_lo, x_hi, at, note="", **kw):
    """Follow from a seed in both directions."""
    c = int(cal.x.to_pixel(x_seed))
    row = cal.y.to_pixel(y_seed)
    p1, lh1 = dp_trace(mask, c, int(cal.x.to_pixel(x_hi)), row, **kw)
    p2, lh2 = dp_trace(mask, c, int(cal.x.to_pixel(x_lo)), row, **kw)
    p1.update(p2)
    return read_path(cal, p1, min(lh1, lh2), at, note)
