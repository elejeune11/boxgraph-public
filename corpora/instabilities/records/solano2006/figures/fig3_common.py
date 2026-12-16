"""Fig. 3 (p. 4): critical end displacement (left axis) and critical load (right axis) vs k_s (log axis).

Shared by fig3_delta.py and fig3_load.py. Everything is found in the image:
the plot box, the major ticks of the three axes (matched to the printed labels
0.000 ... 0.020 on the left, 9.40 ... 9.90 on the right, 100 ... 100000 below),
the horizontal pi^2 line (removed), and the two curves. The displacement curve
falls and the load curve rises; they cross once, so above the crossing column
the upper curve is the displacement, below it the load.
"""
import numpy as np
from scipy import ndimage


def _runs(mask):
    idx = np.flatnonzero(mask)
    if idx.size == 0:
        return []
    cuts = np.flatnonzero(np.diff(idx) > 1)
    starts = np.r_[idx[0], idx[cuts + 1]]
    ends = np.r_[idx[cuts], idx[-1]]
    return list(zip(starts, ends))


def _longest_run(line):
    r = _runs(line)
    return max((b - a + 1 for a, b in r), default=0)


def _centres(line):
    return np.array([(a + b) / 2 for a, b in _runs(line)])


def _fit(px, lab):
    a, b = np.polyfit(px, lab, 1)
    return a, b, float(np.max(np.abs(a * px + b - lab)))


def calibrate(d):
    H, W = d.shape
    vlen = np.array([_longest_run(d[:, c]) for c in range(W)])
    tall = np.flatnonzero(vlen > 0.5 * H)
    xl, xr = tall.min(), tall.max()
    hlen = np.array([_longest_run(d[r, xl:xr + 1]) for r in range(H)])
    wide = np.flatnonzero(hlen > 0.9 * (xr - xl))
    yt, yb = wide.min(), wide.max()
    # left major ticks stick out ~60 px, minor ~30 px: sample 45 px out
    lrows = _centres(d[:, xl - 45])
    lrows = lrows[(lrows > yt - 20) & (lrows < yb + 20)]
    assert len(lrows) == 5, lrows
    left = _fit(lrows, np.array([0.020, 0.015, 0.010, 0.005, 0.000]))
    rrows = _centres(d[:, xr + 45])
    rrows = rrows[(rrows > yt - 20) & (rrows < yb + 20)]
    assert len(rrows) == 11, rrows
    right = _fit(rrows, np.round(np.linspace(9.90, 9.40, 11), 2))
    xcols = _centres(d[yb + 38, :])
    xcols = xcols[(xcols > xl - 20) & (xcols < xr + 20)]
    assert len(xcols) == 4, xcols
    bottom = _fit(np.arange(2, 6, dtype=float), xcols)  # column = a log10(k_s) + b
    return (xl, xr, yt, yb), left, right, bottom


def curves(d, box):
    xl, xr, yt, yb = box
    inner = np.zeros_like(d)
    inner[yt + 5:yb - 4, xl + 5:xr - 4] = d[yt + 5:yb - 4, xl + 5:xr - 4]
    # the pi^2 line: rows dark across most of the box
    frac = inner[:, xl:xr].mean(axis=1)
    line_rows = np.flatnonzero(frac > 0.6)
    inner[line_rows, :] = False
    lab, n = ndimage.label(inner, structure=np.ones((3, 3)))
    keep = np.zeros(n + 1, bool)
    for i, sl in enumerate(ndimage.find_objects(lab), start=1):
        if max(sl[0].stop - sl[0].start, sl[1].stop - sl[1].start) > 400:
            keep[i] = True
    return keep[lab], line_rows


def crossing(c, box):
    """First column, left to right, where the two curves meet (one run after two)."""
    xl, xr, yt, yb = box
    seen_two = False
    for col in range(xl + 6, xr - 5):
        k = len(_runs(c[:, col]))
        if k == 2:
            seen_two = True
        elif k == 1 and seen_two:
            return col
    raise AssertionError("no crossing found")


def read_curve(image, at, which):
    d = image.mean(axis=2) < 128
    box, left, right, bottom = calibrate(d)
    ay, by, ymis = left if which == "delta" else right
    axc, bxc, xmis = bottom
    c, line_rows = curves(d, box)
    xc = crossing(c, box)
    out = []
    for x in at:
        col = int(round(axc * np.log10(x) + bxc))
        runs = sorted(_runs(c[:, col]))  # top first
        if len(runs) != 2:
            out.append({"x": x, "y": None, "note": f"{len(runs)} runs in this column (curves merge, touch a label or the pi^2 line)"})
            continue
        upper_is_delta = col < xc
        pick = 0 if (which == "delta") == upper_is_delta else 1
        a, b = runs[pick]
        if line_rows.size and min(abs(line_rows - a).min(), abs(line_rows - b).min()) < 3:
            out.append({"x": x, "y": None, "note": "run touches the removed pi^2 line"})
            continue
        row = (a + b) / 2
        half = (b - a) / 2 + 2.0 + ymis / abs(ay)
        y = ay * row + by
        lo, hi = sorted([ay * (row + half) + by, ay * (row - half) + by])
        out.append({"x": x, "y": float(y), "lo": float(lo), "hi": float(hi),
                    "px": [col, float(row)], "px_lo": float(row - half), "px_hi": float(row + half),
                    "note": f"run {a}-{b}; crossing at column {xc}; calib misfit x {xmis:.1f}px y {ymis / abs(ay):.1f}px"})
    return out
