"""A smooth path through the dark runs of a mask, column by column (vandenberg1991 figures).

Each column's dark runs are candidate positions of the curve. The path chosen minimises the
sum of (row step)^2 / (column step) - the squared slope, so a path along the steps of
histogram bars (flat, then a jump) costs far more than a smooth curve - plus a penalty for each
column skipped. Columns may be skipped (where bar edges were removed) up to max_gap. With
monotone=True the row may not decrease by more than `tol` px from one point to the next
(a falling density drawn downwards).
"""
import numpy as np


def runs(flags):
    out, start = [], None
    for i, f in enumerate(list(flags) + [False]):
        if f and start is None:
            start = i
        if not f and start is not None:
            out.append((start, i))
            start = None
    return out


def smooth_path(m, c_start, c_end, seed_row, max_gap=20, monotone=False, tol=2.0, skip_cost=0.5,
                max_half=None):
    cols = list(range(c_start, c_end))
    cand = {}
    for c in cols:
        rs = [((s + e - 1) / 2.0, (e - s) / 2.0) for s, e in runs(m[:, c])]
        if max_half is not None:
            rs = [r for r in rs if r[1] <= max_half]
        if rs:
            cand[c] = rs
    if not cand:
        return {}
    c0 = min(cand)
    i0 = int(np.argmin([abs(r[0] - seed_row) for r in cand[c0]]))
    INF = float("inf")
    cost = {(c0, i0): 0.0}
    back = {(c0, i0): None}
    for c in sorted(cand):
        if c <= c0:
            continue
        for j, (rj, hj) in enumerate(cand[c]):
            best, arg = INF, None
            for g in range(1, max_gap + 1):
                p = c - g
                if p < c0:
                    break
                for i, (ri, hi) in enumerate(cand.get(p, [])):
                    k = (p, i)
                    if k not in cost:
                        continue
                    # rows of a tall run (a steep stretch) may join anywhere along it
                    d = rj - ri
                    slack = max(hi, hj)
                    dd = max(abs(d) - slack, 0.0)
                    if monotone and d < -tol - slack:
                        continue
                    v = cost[k] + dd * dd / g + skip_cost * (g - 1)
                    if v < best:
                        best, arg = v, k
            if arg is not None:
                cost[(c, j)] = best
                back[(c, j)] = arg
    # end: the furthest column reached, cheapest there
    last = max(k[0] for k in cost)
    end = min((k for k in cost if k[0] == last), key=lambda k: cost[k])
    path = {}
    k = end
    while k is not None:
        path[k[0]] = cand[k[0]][k[1]]
        k = back[k]
    return path
