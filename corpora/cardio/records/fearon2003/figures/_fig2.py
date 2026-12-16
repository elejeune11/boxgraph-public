"""Shared reading code for Fig. 2 of fearon2003 (PDF p. 3): % change in IMR (black bars) and TMR
(grey bars) after disruption of the microcirculation, in the total group, stenosis absent and
stenosis present, each bar with an upper error bar.

The panel is a raster image embedded in the PDF: at 1200 dpi one image pixel is a block of about
8 x 8 page pixels (`blk`, half the width of the y axis line, which like the error-bar stems is
two image pixels wide). Everything below comes from the
image; the only numbers typed in are the printed tick labels 0, 50, ..., 300.

Calibration
  axes      ink is gray < 200. The x axis is the lowest group of rows with ink over half the width;
            the y axis the leftmost group of columns with ink over 40% of the height.
  y ticks   for each row, the length of the ink run standing left of the y axis; rows whose run is at
            least 0.6 of the longest are ticks, grouped, matched bottom to top to 0, 50, ..., 300;
            straight-line fit, largest misfit reported.
  x         the categories: the k-th pair of bars from the left is group k (1 Total Group,
            2 Stenosis Absent, 3 Stenosis Present, as the labels under the axis read).
Bars
  a row two blocks above the x axis is split into runs of black (gray < 70) and of grey fill
  (70 to 190), each at least 12 blocks wide: black runs are IMR bars, grey runs TMR bars. A bar's
  top is the first inked row (gray < 190) from the top in the columns a quarter of the bar width
  either side of its centre (clear of the error bar's stem); the value is half a block below it (the
  middle of the top border), +- (one block + the misfit).
Error bars
  the stem is the ink inside the bar's columns just above its top; it is followed upward (gaps of up
  to two blocks bridged) to its cap; the upper end is the middle of the cap (two image pixels thick, so one block below
  its top row). The lower
  end is hidden inside the bar and is taken as the mirror of the upper end about the bar's value.
  Outer ends: +- (one block + the misfit).
"""

import numpy as np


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


def _run(line):
    n = 0
    while n < len(line) and line[n]:
        n += 1
    return n


def calibrate(image):
    g = image[..., :3].astype(float).mean(axis=2)
    ink = g < 200
    H, W = ink.shape
    xr = _groups(np.flatnonzero(ink.sum(1) > 0.5 * W))[-1]
    yc = _groups(np.flatnonzero(ink.sum(0) > 0.4 * H))[0]
    blk = max(len(yc) // 2, 1)  # the axis line is two image pixels wide
    left = np.array([_run(ink[r, : yc[0]][::-1]) for r in range(H)])
    left[xr[-1] + 2:] = 0
    big = left >= 0.6 * left.max()
    yt = sorted([float(np.mean(gg)) + 0.5 for gg in _groups(np.flatnonzero(big))], reverse=True)
    labels = [0, 50, 100, 150, 200, 250, 300]
    if len(yt) != len(labels):
        raise ValueError(f"y axis: {len(yt)} ticks for {len(labels)} labels: {yt}")
    b, a = np.polyfit(np.array(yt), np.array(labels, float), 1)
    mis = float(np.max(np.abs((np.array(labels) - a) / b - np.array(yt))))
    return {"g": g, "xr": xr, "yc": yc, "blk": blk, "a": a, "b": b, "mis": mis}


def read_series(image, series):
    cal = calibrate(image)
    g, blk, a, b, mis = cal["g"], cal["blk"], cal["a"], cal["b"], cal["mis"]
    row = cal["xr"][0] - 2 * blk
    line = g[row]
    sel = line < 70 if series == "black" else (line >= 70) & (line < 190)
    bars = [gg for gg in _groups(np.flatnonzero(sel)) if len(gg) >= 12 * blk and gg[0] > cal["yc"][-1]]
    out = []
    for k, gg in enumerate(bars, start=1):
        c0, c1 = gg[0], gg[-1]
        cen = (c0 + c1) / 2.0
        q = (c1 - c0) / 4.0
        tops = []
        for c in (int(cen - q), int(cen + q)):
            col = g[: row, c] < 190
            # the top: the first row from which ink runs unbroken down to the sampling row
            r = row
            while r > 0 and col[r - 1]:
                r -= 1
            tops.append(r)
        top = float(np.mean(tops))
        prow = top + blk / 2.0
        y = a + b * prow
        h = blk + mis
        # the error bar's stem: ink just above the bar inside its columns
        probe = g[int(top) - 3 * blk: int(top) - blk, c0: c1 + 1] < 200
        cols = np.flatnonzero(probe.any(axis=0))
        rec = {"x": float(k), "y": float(y), "lo": float(a + b * (prow + h)), "hi": float(a + b * (prow - h)),
               "px": [float(cen), float(prow)], "px_lo": float(prow - h), "px_hi": float(prow + h)}
        if len(cols) == 0:
            rec["note"] = f"bar {c1 - c0 + 1} px wide; no error bar found above it; misfit {mis:.1f} px"
            out.append(rec)
            continue
        # the stem is the run of inked columns nearest the bar's centre (the neighbouring bar's
        # outline can fall inside the sampled columns)
        runs = _groups(cols + c0)
        stem_run = min(runs, key=lambda rr: abs((rr[0] + rr[-1]) / 2.0 - cen))
        sc = int(round((stem_run[0] + stem_run[-1]) / 2.0))
        stem = (g[:, max(sc - blk, 0): sc + blk + 1] < 200).any(axis=1)
        r = int(top) - blk
        gap = 0
        last = r
        while r > 0:
            if stem[r]:
                last = r
                gap = 0
            else:
                gap += 1
                if gap > 2 * blk:
                    break
            r -= 1
        erow = last + float(blk)  # the cap, like the stem, is two image pixels thick
        bar_hi = a + b * erow
        bar_lo = 2 * y - bar_hi
        e = abs(b) * (blk + mis)
        rec.update({"bar_hi": float(bar_hi), "bar_lo": float(bar_lo), "bar_hi_outer": float(bar_hi + e),
                    "bar_lo_outer": float(bar_lo - e),
                    "note": f"bar {c1 - c0 + 1} px wide; error bar upper end read at row {erow:.0f}, lower end "
                            f"hidden in the bar, taken as the mirror; misfit {mis:.1f} px"})
        out.append(rec)
    return out
