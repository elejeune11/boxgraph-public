"""Fig. 4(d) (PDF p. 6): computational time (s) of the analysis by method, horizontal stacked bars:
segmentation (blue), morphological measurements (orange), others (green). Bars from the top, by
their printed labels: DL (DF=2), DL, AC (DF=2), AC (DF = 1 where not printed).

Calibration: the plot frame is the dark lines spanning most of the crop (see _rota.lines); the x
ticks point up from the bottom frame line at every 50 s, labelled 0 ... 1400 (0 and 1400 at the
left and right frame lines). A straight line is fitted through the frame lines and ticks.

Bars: a bar is a band of rows where blue (MATLAB (0, 114, 189)) starts within 15 px of the left
frame line (the legend's patches start far from it). On the band's middle 40% of rows, each
column is classed by colour (blue, orange (217, 83, 25), green (119, 172, 48), other); the end of
a segment is the midpoint between the last column of its colour and the first column of the
next (the dark outline between them is a few px wide); the bar's end is the middle of the dark
outline after the last green column. Interval: half the outline gap plus 2 px plus the
calibration misfit.
"""
import importlib.util
from pathlib import Path

import numpy as np

_spec = importlib.util.spec_from_file_location("rota_fig", Path(__file__).with_name("_rota.py"))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)

X_LABELS = list(range(0, 1401, 50))
BARS = [("DL", 2), ("DL", 1), ("AC", 2), ("AC", 1)]  # from the top, as labelled


def classify(image):
    im = image[..., :3].astype(int)
    r, g, b = im[..., 0], im[..., 1], im[..., 2]
    cls = np.zeros(r.shape, int)
    cls[(b - r > 70) & (b > 120)] = 1  # blue
    cls[(r > 170) & (r - g > 70) & (r - b > 110)] = 2  # orange
    cls[(g - r > 30) & (g - b > 60) & (g > 110)] = 3  # green
    return cls


def calibrate(image):
    ink = F.gray(image) < 190
    rows = F.lines(ink, 0, 0.5)
    cols = F.lines(ink, 1, 0.5)
    bot, left, right = rows[-1], cols[0], cols[-1]
    xb, xt = (left[0] + left[1] - 1) / 2.0, (right[0] + right[1] - 1) / 2.0
    xc = [p for p in F.tick_candidates(ink, bot, "x", -1, 6, 80, left[1], right[0])
          if abs(p - xb) > 15 and abs(p - xt) > 15]
    return F.fit_axis([xb] + xc + [xt], X_LABELS, "linear", "x"), xb, ink


def segments(image):
    """For each bar: (method, DF, [end of blue, end of orange, end of green], [half gaps], row)."""
    x, xb, ink = calibrate(image)
    cls = classify(image)
    H, W = cls.shape
    first_blue = np.array([np.argmax(cls[r] == 1) if np.any(cls[r] == 1) else W for r in range(H)])
    band = np.abs(first_blue - xb) <= 15
    bands = [(s, e) for s, e in F.runs(band) if e - s > 20]
    out = []
    for (s, e), (meth, df) in zip(bands, BARS):
        h = e - s
        rows = range(s + int(0.3 * h), e - int(0.3 * h))
        c = np.array([np.bincount(cls[rows, j], minlength=4).argmax() for j in range(W)])
        # the bar is the run of coloured columns from the left frame, bridging the outlines
        # (gaps under 20 px); anything after (the legend's patches) is cut
        j, gap = int(xb) + 1, 0
        while j < W and gap < 20:
            gap = 0 if c[j] > 0 else gap + 1
            j += 1
        c[j:] = 0
        ends, gaps = [], []
        for k in (1, 2, 3):
            idx = np.flatnonzero(c == k)
            last = int(idx.max())
            if k < 3:
                nxt = int(np.flatnonzero((c == k + 1) & (np.arange(W) > last)).min())
            else:
                # the outline after the last green column: dark pixels, then paper
                g = F.gray(image)[rows].mean(axis=0)
                j = last + 1
                while j < W and g[j] > 200:
                    j += 1
                darkest = j
                while j < W and g[j] < 200:
                    if g[j] < g[darkest]:
                        darkest = j
                    j += 1
                nxt = 2 * darkest - last
            ends.append((last + nxt) / 2.0)
            gaps.append((nxt - last) / 2.0)
        out.append((meth, df, ends, gaps, (s + e) / 2.0, x))
    return out


def read_end(image, method, k):
    """k: 0 segmentation, 1 morphological measurements, 2 others (the bar's total)."""
    res = []
    for meth, df, ends, gaps, row, x in segments(image):
        if meth != method:
            continue
        err = gaps[k] + 2.0 + x.mis
        v = x.value(ends[k])
        lo, hi = x.value(ends[k] - err), x.value(ends[k] + err)
        res.append({"x": float(df), "y": v, "lo": lo, "hi": hi, "px": [ends[k], row],
                    "note": f"{meth} DF={df}: segment end at column {ends[k]:.1f} +/- {err:.1f} px (cumulative time)"})
    return sorted(res, key=lambda d: d["x"])
