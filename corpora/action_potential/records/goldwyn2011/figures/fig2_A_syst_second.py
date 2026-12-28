"""Fig. 2(A), red ('Syst. Size') mean ISI points: second, independent reading.

Axes: centre lines of the y axis (0) and of the 4, 8 and 12 ticks for x; centre lines of the x axis (0)
and of the 50 tick for y. The red is drawn over the black, blue and green and under the cyan, so a red
border is real unless cyan touches it. Each point is a pair of error-bar caps, one stroke thick, joined
to its neighbours by a stroke of the same thickness.
"""

import numpy as np


def _runs(mask):
    d = np.diff(np.concatenate([[0], mask.astype(int), [0]]))
    return list(zip(np.flatnonzero(d == 1), np.flatnonzero(d == -1) - 1, strict=True))


def _axes(im):
    """x and y calibration lines, the stroke thickness and the x misfit in pixels."""
    dark = im.max(axis=2) < 70
    h, w = dark.shape
    # the y axis: the first long dark column run; the x axis: the long dark row run right of it
    cols = [r for r in _runs(dark[int(0.8 * h) : int(0.88 * h)].all(axis=0)) if r[1] - r[0] > 8]
    c0, c1 = cols[0]
    span = dark[:, c1 + 200 : c1 + 700].all(axis=1)
    r0, r1 = [r for r in _runs(span) if r[1] - r[0] > 8][-1]
    left, base = (c0 + c1) / 2, (r0 + r1) / 2
    ticks = [(a + b) / 2 for a, b in _runs(dark[r0 - 10, c1 + 5 :]) if 10 < b - a < 25]
    ticks = [left] + [t + c1 + 5 for t in ticks]
    if len(ticks) != 4:
        raise ValueError(f"expected the 4, 8 and 12 ticks, found {ticks}")
    px = np.polyfit([0, 4, 8, 12], ticks, 1)
    misfit = float(np.abs(np.polyval(px, [0, 4, 8, 12]) - ticks).max())
    # the 50 tick: the only bare dark mark beside the y axis in the middle of its height
    mid = [r for r in _runs(dark[: r0 - 50, c1 + 12]) if 10 < r[1] - r[0] < 25 and r[0] > 0.3 * h]
    if len(mid) != 1:
        raise ValueError(f"expected one y tick, found {mid}")
    y50 = (mid[0][0] + mid[0][1]) / 2
    return px, misfit, base, (base - y50) / 50, r1 - r0 + 1


def read(image, at):
    im = np.asarray(image).astype(int)[..., :3]
    red_c, green_c, blue_c = im[..., 0], im[..., 1], im[..., 2]
    red = (red_c > 180) & (green_c < 90) & (blue_c < 90)
    cyan = (green_c > 150) & (blue_c > 140) & (red_c < 120)
    px, x_misfit, base, per_ms, w = _axes(im)

    def extent(col, near):
        """Red run of a column nearest a row: top, bottom, and whether each border is real."""
        runs = [r for r in _runs(red[:, col]) if r[1] - r[0] >= 1]
        if not runs:
            return None
        a, b = min(runs, key=lambda r: abs((r[0] + r[1]) / 2 - near))
        return a, b, not cyan[a - 4 : a, col].any(), not cyan[b + 1 : b + 5, col].any()

    def rough(col):
        """Middle of the red in a column, below the legend's sample line where they share a column."""
        rows = [r for r in _runs(red[:, col]) if r[1] - r[0] >= 1]
        return (rows[-1][0] + rows[-1][1]) / 2 if rows else None

    def side(v, sign):
        """The joining stroke's centre line on one side of a point, extended to the point."""
        ds, tops, bottoms = [], [], []
        for d in range(32, 66):
            c = int(round(v + sign * d))
            near = rough(c)
            if near is None:
                continue
            a, b, top, bottom = extent(c, near)
            ds.append(c - v)
            tops.append(a if top else np.nan)
            bottoms.append(b if bottom else np.nan)
        ds, tops, bottoms = map(np.array, (ds, tops, bottoms))
        ends = []
        for edge, way in ((tops, 1), (bottoms, -1)):
            ok = np.isfinite(edge)
            if ok.sum() >= 15:
                slope, at_v = np.polyfit(ds[ok], edge[ok], 1)
                half = (w * np.hypot(1, slope) - 1) / 2  # the stroke's vertical half thickness
                ends.append(at_v + way * half)
        return (float(np.mean(ends)), len(ends)) if ends else None

    out = []
    for x in at:
        v = float(np.polyval(px, x))
        sides = [s for s in ([side(v, 1)] if x < 12 else []) + ([side(v, -1)] if x > 0 else []) if s]
        if not sides:
            out.append({"x": x, "y": None, "note": "no border of the red stroke shows"})
            continue
        line = float(np.mean([s[0] for s in sides]))
        # the caps: columns within the caps (half width 26 px) and clear of the steep joining strokes
        cols = [int(round(v + s * d)) for s in (-1, 1) for d in range(18, 24)]
        tops, bottoms = [], []
        for c in cols:
            if x == 0 and c < v or x == 12 and c > v:
                continue
            rows = np.flatnonzero(red[:, c])
            rows = rows[np.abs(rows - line) < 45]
            if not len(rows):
                continue
            a, b = rows[0], rows[-1]
            if not cyan[a - 4 : a, c].any():
                tops.append(a)
            if not cyan[b + 1 : b + 5, c].any():
                bottoms.append(b)
        if x == 0:
            # the mean from the stroke; the upper cap's lower border shows under the cyan cap
            row, tol = line, 8.0
            c = int(round(v + 20))
            first = _runs(red[: int(line), c])[0]
            sem = line - (first[1] - (w - 1) / 2)
            how = "stroke to the point; bar from the upper cap's lower border (cyan over the rest)"
        elif tops and bottoms:
            # the joining strokes leave a cap on one side only: highest top and lowest bottom are
            # taken where the stroke does not widen it
            top, bottom = np.max(tops), np.min(bottoms)
            row, tol = (top + bottom) / 2, 2.0
            sem = (bottom - top + 1 - w) / 2
            how = "middle of the two caps, both borders showing"
        else:
            # one cap border shows: with no error bar the point is half a stroke inside it; the
            # strokes, drawn slightly smoothed, give the other estimate. Take the middle of the two.
            if tops:
                cap = np.max(tops) + (w - 1) / 2
            elif bottoms:
                cap = np.min(bottoms) - (w - 1) / 2
            else:
                cap = line
            row = (line + cap) / 2
            tol = 2.0 + abs(line - cap) / 2
            sem = abs(cap - row)
            how = f"one cap border under the cyan: strokes and visible border, {abs(line - cap):.1f} px apart"
        sem = max(float(sem), 0.0)
        # calibration: 1 px on the x axis line and on the 50 tick
        frac = (base - row) / (50 * per_ms)
        half = float(np.hypot(tol, np.hypot(1 - frac, frac))) / per_ms
        y = float((base - row) / per_ms)
        bar = sem / per_ms
        out.append(
            {
                "x": x,
                "y": y,
                "lo": y - half,
                "hi": y + half,
                "bar_lo": y - bar,
                "bar_hi": y + bar,
                "bar_lo_outer": y - bar - half,
                "bar_hi_outer": y + bar + half,
                "px": [v, float(row)],
                "px_lo": float(row - half * per_ms),
                "px_hi": float(row + half * per_ms),
                "note": f"{how}; strokes alone give {(base - line) / per_ms:.2f}; x fit misfit {x_misfit:.2f} px",
            }
        )
    return out
