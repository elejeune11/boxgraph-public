"""Fig. 5 (PDF p. 6): horizontal bar graph of mean lumen diameter ± SD of the 36 main-artery
subsegments in right-dominant normal men. Bars run rightwards from the y axis (diameter 0); each
bar has an SD error bar drawn to the right of its end (a horizontal line ending in a short cap);
the left half of the error bar is hidden inside the bar and is taken as the mirror of the right.

Calibration, from the image (after removing the scan's ~0.16 degree tilt with boxgraph.digitize.deskew):
- the x axis is the lowest long horizontal ink line; the ticks hang below it. The tick columns are
  the centres of ink runs in the band 1-13 px under the axis; they are matched in order to the
  ticks 0.5, 1, 1.5, ..., 5 (labelled 1, ..., 5, with unlabelled half-unit ticks between; the 0 tick merges with the y axis line, which is used instead as 0:
  the centre of the longest vertical ink line at the left). A straight line is fitted; its
  largest misfit (px) widens every interval.

Bars: rows near the y axis (columns 10-150 px right of it) with ink in at least 40% of columns
form a bar band; bands are numbered from the top. The figure's row order (as labelled on the axis)
is R1p..R4d, LMp..LMd, L1p..L4d, C1p..C3d, mapped to the record's subsegment ordinal (quantities.yaml).

A bar's value is the centre of its right outline: over the bar's inner rows (12 px in from the band,
clear of the top and bottom outlines), the columns that are at least 85% ink; the last run of such
columns that starts within the bar's reach (how far its top and bottom outlines run unbroken from
the y axis, in rows 2-13 px inside the band) is the right outline (the hatching inside, the dashed grid lines and the thin error bar all
cover far less). Interval: half the outline width + 2 px + the calibration misfit.

The error bar: its row is the centre of the ink 20 px right of the bar's end, in the bar's inner
rows; along rows within 15 px of it (and at least 6 px inside the band) the ink continues right as a line; the cap is the last columns where the ink is at
least 1.5x as tall as the line; its centre is the SD end.
"""

import numpy as np

from boxgraph.digitize import deskew

INK = 128
# figure order (top to bottom) -> main_subsegment_ordinal (LMp=1 ... R4d=39)
ORDER = list(range(28, 40)) + [1, 2, 3] + list(range(4, 16)) + list(range(16, 25))
TICK_LABELS = [0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0, 4.5, 5.0]


def _runs(v):
    d = np.diff(np.concatenate([[0], np.asarray(v, int), [0]]))
    return list(zip(np.flatnonzero(d == 1).tolist(), np.flatnonzero(d == -1).tolist()))


def _run_from(row, start, gap=3):
    """End (exclusive) of the ink run beginning at `start`, bridging gaps up to `gap` px."""
    c, n = start, len(row)
    last = start
    while c < n:
        if row[c]:
            last = c
        elif c - last > gap:
            break
        c += 1
    return last + 1


def calibrate(image):
    img = deskew(np.asarray(image)[..., :3])
    ink = img.astype(float).mean(axis=2) < INK
    H, W = ink.shape
    cs = ink.sum(axis=0)
    ycols = np.flatnonzero(cs >= 0.8 * H)
    ya0, ya1 = _runs(np.isin(np.arange(W), ycols))[0]
    rs = ink.sum(axis=1)
    xrows = np.flatnonzero(rs >= 0.6 * W)
    xa0, xa1 = _runs(np.isin(np.arange(H), xrows))[-1]
    band = ink[xa1 + 1: xa1 + 13, ya1 + 20: W].sum(axis=0) >= 0.8 * 12
    ticks = [(a + b - 1) / 2.0 + ya1 + 20 for a, b in _runs(band) if b - a < 40]
    # drop the right frame line if it was caught
    ticks = [t for t in ticks if t < W - 80]
    if len(ticks) != len(TICK_LABELS):
        raise RuntimeError(f"expected {len(TICK_LABELS)} ticks, found {len(ticks)}: {ticks}")
    p = np.array([(ya0 + ya1 - 1) / 2.0] + ticks)
    v = np.array([0.0] + TICK_LABELS)
    b, a = np.polyfit(p, v, 1)
    mis = float(np.max(np.abs((v - (a + b * p)) / b)))
    near = ink[:, ya1 + 10: ya1 + 150].mean(axis=1) >= 0.4
    bars = [(s, e) for s, e in _runs(near[: xa0]) if e - s > 25]
    frame = _runs(np.isin(np.arange(W), ycols))[-1][0]
    return dict(img=img, ink=ink, a=a, b=b, mis=mis, ya1=ya1, bars=bars, ntick=len(ticks), frame=frame)


def read(image, at):
    cal = calibrate(image)
    ink, ya1 = cal["ink"], cal["ya1"]
    W = ink.shape[1]
    if len(cal["bars"]) != len(ORDER):
        raise RuntimeError(f"expected {len(ORDER)} bars, found {len(cal['bars'])}")

    def val(c):
        return cal["a"] + cal["b"] * c

    out = []
    for x in at:
        k = ORDER.index(int(round(x)))
        r0, r1 = cal["bars"][k]
        # the bar's inner rows (12 px in from its band, clear of the outlines and the leftover tilt)
        frac = ink[r0 + 12: r1 - 12, :].mean(axis=0)
        full = frac >= 0.85
        full[: ya1 + 5] = False
        full[cal["frame"] - 5:] = False  # the right frame line
        # how far the bar reaches: its top and bottom outlines, followed from the y axis
        top_on = ink[r0 + 2: r0 + 13, :].any(axis=0)
        bot_on = ink[r1 - 13: r1 - 2, :].any(axis=0)
        reach = min(_run_from(top_on, ya1 + 2, gap=3), _run_from(bot_on, ya1 + 2, gap=3))
        runs = [(s, e) for s, e in _runs(full) if s <= reach + 3]
        # the right outline: the last run of full columns within the bar's reach
        s, e = runs[-1]
        lw = e - s
        edge = (s + e - 1) / 2.0
        outer = float(e)
        tol = lw / 2.0 + 2 + cal["mis"]
        y = val(edge)
        lo, hi = val(edge - tol), val(edge + tol)
        # the error bar's row: the ink rows 20 px right of the bar end
        col = ink[r0 + 12: r1 - 12, e + 20]
        rr = np.flatnonzero(col)
        if len(rr) == 0:
            out.append({"x": x, "y": y, "lo": lo, "hi": hi, "px": [edge, float((r0 + r1) / 2)],
                        "note": f"bar {k + 1} from the top: no error bar found"})
            continue
        rc = int(round(r0 + 12 + rr.mean()))
        # error bar: along the centre rows, the ink run that continues right of the bar's end
        # (rows kept within the bar's band, clear of the frame and the neighbouring bars)
        win = ink[max(rc - 15, r0 + 6): min(rc + 16, r1 - 6), :]
        line = win.any(axis=0)
        end = _run_from(line, int(outer) - 2, gap=2)
        heights = win.sum(axis=0)
        seg = np.arange(int(outer) + 5, end)
        if len(seg) < 10:
            out.append({"x": x, "y": y, "lo": lo, "hi": hi, "px": [edge, float(rc)],
                        "note": f"bar {k + 1} from the top: no error bar found"})
            continue
        thick = float(np.median(heights[seg]))
        capcols = seg[heights[seg] >= 1.5 * thick]
        capcols = capcols[capcols > end - 40] if len(capcols) else capcols
        if len(capcols):
            cap = (capcols.min() + capcols.max()) / 2.0
            ctol = (capcols.max() - capcols.min() + 1) / 2.0 + 2 + cal["mis"]
        else:
            cap = end - thick / 2.0
            ctol = thick + 2 + cal["mis"]
        hi_end = val(cap)
        lo_end = 2 * y - hi_end
        out.append({
            "x": x, "y": y, "lo": lo, "hi": hi, "px": [edge, float(rc)],
            "bar_lo": lo_end, "bar_hi": hi_end,
            "bar_lo_outer": 2 * lo - val(cap + ctol), "bar_hi_outer": val(cap + ctol),
            "note": (f"bar {k + 1} from the top; outline {lw} px; cap centre at column {cap:.1f}; "
                     f"the left half of the error bar is hidden in the bar and taken as the mirror of the "
                     f"right; {cal['ntick'] + 1} marks, misfit {cal['mis']:.2f} px"),
        })
    return out
