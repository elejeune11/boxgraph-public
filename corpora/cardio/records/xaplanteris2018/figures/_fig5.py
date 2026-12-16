"""Shared reading code for Fig. 5 (PDF p. 6): Pd/Pa at rest and in hyperemia (FFR), without and with the
RayFlow catheter, one line per vessel (n = 25) joining a square marker in the 'without' column to one in
the 'with' column. Two panels side by side (Rest, Hyperemia) share one y axis.

The figure is a low-resolution raster in the PDF (about 200 dpi; 6 x 6 px blocks at 1200 dpi). The only
numbers typed in are the y tick labels 0.7, 0.8, 0.9, 1.0.

Calibration
  y axis    the column with the longest vertical run of ink (gray < 200) in the left fifth; ticks are
            the short runs sticking out left of it, the evenly spaced set of four (as in _dots._pick),
            fitted by a straight line; the largest misfit is reported and added to every interval.
Markers
  marker columns: the black ink (gray < 60) opened by a 9 x 9 square (lines are thinner, markers and
  thick horizontal lines stay) is projected on the x axis; the four strongest peaks, at least 200 px
  apart, are the without/with columns of Rest and Hyperemia, left to right. In each column, rows with
  black ink within 6 px of the column centre form runs; each run is a marker (its centre). Values are
  printed to 0.01 (about 48 px), so markers of different values do not touch; vessels with the same
  value share one marker.
Pairs
  every (without, with) pair of markers of one panel is tested: a straight segment between their
  centres, sampled every 4 px from 20 px inside each end, must find ink (gray < 110) within 5 px across
  it at 97% of the samples. Each segment found is one read vessel. Vessels with identical value pairs
  share one segment and are read once, so fewer than 25 are found.
Intervals (95%)
  each value: marker centre +- (1 native pixel, 6 px, + the calibration misfit).
"""

import numpy as np
from scipy import ndimage


def _groups(idx):
    out, cur = [], []
    for i in idx:
        if cur and i != cur[-1] + 1:
            out.append(cur)
            cur = []
        cur.append(int(i))
    if cur:
        out.append(cur)
    return out


def _load_dots():
    import importlib.util
    from pathlib import Path
    spec = importlib.util.spec_from_file_location("xaplanteris2018_dots", Path(__file__).with_name("_dots.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def calibrate(image, ylabels=(0.7, 0.8, 0.9, 1.0)):
    dots = _load_dots()
    img = image[..., :3].astype(float)
    g = img.mean(axis=2)
    H, W = g.shape
    d = g < 200
    # the figure's frame line runs down the crop's left edge: columns within 40 px of it are skipped
    runs = [dots._longest_run(d[:, c]) if c >= 40 else (0, 0) for c in range(W // 5)]
    lens = np.array([r[0] for r in runs])
    cols = dots._groups(np.flatnonzero(lens >= 0.95 * lens.max()))
    grp = cols[0]
    yc0, yc1 = grp[0], grp[-1]
    top = runs[grp[0]][1]
    bot = top + lens[grp[0]]
    left = np.zeros(H, int)
    for r in range(top, min(bot + 1, H)):
        n = 0
        c = yc0 - 1
        while c >= 0 and d[r, c]:
            n += 1
            c -= 1
        left[r] = n
    dark = 255.0 - g
    yt = dots._pick(left, dark[:, max(yc0 - 30, 0): yc0].sum(axis=1), len(ylabels))
    ya, yb, ym, yt = dots._fit_y(yt, list(ylabels))
    return {"g": g, "y": (ya, yb, ym), "yticks": yt, "yaxis": (yc0, yc1), "top": top, "bot": bot}


def columns(cal):
    g = cal["g"]
    H, W = g.shape
    core = ndimage.binary_opening(g < 60, structure=np.ones((9, 9), bool))
    core[:, : cal["yaxis"][1] + 10] = False
    core[cal["bot"]:, :] = False
    prof = core.sum(axis=0).astype(float)
    prof = ndimage.uniform_filter1d(prof, 9)
    order = np.argsort(-prof)
    picked = []
    for c in order:
        if all(abs(c - p) >= 200 for p in picked):
            picked.append(int(c))
        if len(picked) == 4:
            break
    picked.sort()
    # refine each column centre: centroid of the profile within 15 px
    out = []
    for c in picked:
        lo, hi = max(c - 15, 0), min(c + 16, W)
        w = prof[lo:hi]
        out.append(float((w * np.arange(lo, hi)).sum() / w.sum()) + 0.5)
    return out


def markers(cal, col):
    g = cal["g"]
    c = int(col)
    band = (g[:, c - 6: c + 7] < 60).any(axis=1)
    band[cal["bot"] - 5:] = False
    band[: cal["top"]] = False
    out = []
    for gg in _groups(np.flatnonzero(band)):
        if 8 <= len(gg) <= 30:  # longer runs are the 'without/with catheter' labels below
            out.append(0.5 * (gg[0] + gg[-1] + 1))
    return out


def joined(g, a, b, step=4.0, inset=20.0):
    (xa, ya), (xb, yb) = a, b
    L = np.hypot(xb - xa, yb - ya)
    ts = np.arange(inset, L - inset, step) / L
    hits = 0
    for t in ts:
        x = xa + t * (xb - xa)
        y = ya + t * (yb - ya)
        r0, r1 = int(y - 5), int(y + 6)
        if (g[r0:r1, int(x)] < 110).any():
            hits += 1
    return hits >= 0.97 * len(ts)


def read_panel(image, panel):
    """panel 0 = Rest, 1 = Hyperemia. Returns one reading per segment: x = Pd/Pa without catheter,
    y = with catheter."""
    cal = calibrate(image)
    cols = columns(cal)
    cl, cr = cols[2 * panel], cols[2 * panel + 1]
    ml, mr = markers(cal, cl), markers(cal, cr)
    ya, yb, ym = cal["y"]
    half = 6.0 + ym
    res = []
    for a in ml:
        for b in mr:
            if joined(cal["g"], (cl, a), (cr, b)):
                x = ya + yb * a
                y = ya + yb * b
                ylo, yhi = sorted([ya + yb * (b + half), ya + yb * (b - half)])
                res.append({"x": float(x), "y": float(y), "lo": float(ylo), "hi": float(yhi),
                            "px": [float(cr), float(b)], "px_lo": float(b - half), "px_hi": float(b + half),
                            "note": f"segment from the 'without' marker at row {a:.0f} (x +-{abs(yb) * half:.3g}) "
                                    f"to the 'with' marker at row {b:.0f}; y misfit {ym:.1f} px"})
    res.sort(key=lambda p: (p["x"], p["y"]))
    return res
