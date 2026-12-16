"""Shared reading code for the bar histograms of vandenberg1991 (Figs. 3, 4, 5, 9).

Everything is taken from the image: the y axis is the longest dark column in the left part,
the baseline the longest dark row in the lower part; y ticks are short marks left of the
y axis, the lowest one at the baseline is 0, each next one up adds the printed step; x ticks
are short marks below the baseline.
"""
import numpy as np


def centers(flags):
    out, start = [], None
    for i, f in enumerate(list(flags) + [False]):
        if f and start is None:
            start = i
        if not f and start is not None:
            out.append((start + i - 1) / 2.0)
            start = None
    return out


def runs(flags):
    out, start = [], None
    for i, f in enumerate(list(flags) + [False]):
        if f and start is None:
            start = i
        if not f and start is not None:
            out.append((start, i))
            start = None
    return out


def dark_mask(image, thr=150):
    return image.astype(float).mean(axis=2) < thr


def longest_run(v, gap=3):
    best, start, last = 0, None, None
    for i, x in enumerate(list(v) + [False] * (gap + 1)):
        if x:
            if start is None:
                start = i
            last = i
        elif start is not None and i - last > gap:
            best = max(best, last + 1 - start)
            start = None
    return best


def y_axis_col(m, frac=0.5):
    """The y axis: the leftmost column whose longest unbroken dark run is near the longest
    of the left part (a hatched bar has many dark pixels but no unbroken run)."""
    h, w = m.shape
    s = np.array([longest_run(m[:, c]) for c in range(int(w * frac))], dtype=float)
    c = int(np.argmax(s >= 0.75 * s.max()))
    while c + 1 < len(s) and s[c + 1] > s[c]:
        c += 1
    c0, c1 = c, c
    while c0 > 0 and s[c0 - 1] > 0.6 * s[c]:
        c0 -= 1
    while c1 < len(s) - 1 and s[c1 + 1] > 0.6 * s[c]:
        c1 += 1
    return c0, c1


def baseline_row(m, c_from, frac=0.4):
    h, w = m.shape
    s = m[:, c_from:].sum(axis=1)
    lo = int(h * (1 - frac))
    r = lo + int(np.argmax(s[lo:]))
    r0, r1 = r, r
    while s[r0 - 1] > 0.6 * s[r]:
        r0 -= 1
    while r1 < h - 1 and s[r1 + 1] > 0.6 * s[r]:
        r1 += 1
    return r0, r1


def y_ticks(m, c0, r_top, r_bot, length=(15, 60)):
    """Rows of the short marks just left of the y axis (columns c0-length .. c0-4)."""
    band = m[:, c0 - length[0] - 4: c0 - 4]
    good = band.sum(axis=1) >= band.shape[1] - 1
    good[:r_top] = False
    good[r_bot + 1:] = False
    return [c for c in centers(good)]


def x_ticks(m, r1, c_left, c_right, length=(8, 30)):
    band = m[r1 + 4: r1 + 4 + length[0], :]
    good = band.sum(axis=0) >= band.shape[0] - 1
    good[: c_left] = False
    good[c_right:] = False
    return centers(good)


def calibrate_y(ticks, zero_row, step, scale="linear"):
    """Value of each tick by counting steps from the baseline; least-squares fit."""
    ticks = sorted(ticks, reverse=True)
    dy = float(np.median(-np.diff(ticks)))
    vals = [round((zero_row - t) / dy) * step for t in ticks]
    p = np.polyfit(ticks, vals, 1)
    mis = float(np.max(np.abs(np.polyval(p, ticks) - vals)))
    return p, mis, ticks, vals


def edge_col(m, c, base_row, win=12):
    """The column near c with the longest dark run going up from just above the baseline
    (a bar's vertical edge), allowing 5-px gaps of the scan."""
    best, bc = -1, c
    for col in range(max(c - win, 0), min(c + win + 1, m.shape[1])):
        r, n, gap = base_row - 1, 0, 0
        while r >= 0 and gap <= 6:
            if m[r, col]:
                n += 1 + gap
                gap = 0
            else:
                gap += 1
            r -= 1
        if n > best:
            best, bc = n, col
    return bc, best


def bar_top_edges(m, c0, c1, base_row, thick, win=12):
    """bar_top with the side edges searched for near c0 and c1."""
    a, _ = edge_col(m, c0, base_row, win)
    b, _ = edge_col(m, c1, base_row, win)
    if b - a < 12:
        return None, None, (a, b)
    row, edge = bar_top(m, a, b, base_row, thick)
    return row, edge, (a, b)


def bar_top(m, c0, c1, base_row, thick, min_frac=0.95):
    """Row of the top edge of a bar spanning columns c0..c1 (exclusive), above the
    baseline: the highest row whose interior is dark across, with both side edges dark
    from there down to the baseline. Returns (row, edge_rows) or (None, None) when no
    bar stands above the baseline line."""
    inner = m[:, c0 + 3: c1 - 3]
    if inner.shape[1] < 3:
        return None, None
    full = inner.mean(axis=1) >= min_frac
    # side edges: a dark column within 4 px of c0 and of c1
    left = m[:, max(c0 - 4, 0): c0 + 5].any(axis=1)
    right = m[:, c1 - 5: c1 + 4].any(axis=1)
    cands = [r for r in range(base_row - thick - 2) if full[r]]
    for r in cands:
        if left[r:base_row].mean() > 0.85 and right[r:base_row].mean() > 0.85:
            # the edge's thickness: the run of full rows from r down
            e = r
            while e + 1 < base_row and full[e + 1]:
                e += 1
            if e >= base_row - thick - 2:  # the edge merges into the baseline
                return None, None
            return (r + e) / 2.0, (r, e)
    return None, None
