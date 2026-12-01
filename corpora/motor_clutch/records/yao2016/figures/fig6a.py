"""Fig. 6a, right panel (p. 7): measured distribution of the talin N-to-C displacement in cells (from
ref. 15): orange bars drawn as cylinders, no y axis but a vertical scale bar labelled "150 counts".

Calibration, from the image:
- y: the scale bar is the longest dark vertical line on the right; its two end caps (short dark
  horizontal lines) are 0 and 150 counts, each taken at its centre row;
- x: the dark tick marks under the bars are matched left to right to the printed labels 10, 30, ...,
  290 nm, and a straight line fitted through them (misfit reported).
Bars: runs of columns holding coloured (orange) ink. A bar's top is the top of the coloured ink in its
middle 40 % of columns (median), the top of the cylinder's elliptical cap. Which row of the cap stands
for the value is not known, so the 95 % interval spans the cap (the drop of the top edge from the
middle to the sides of the bar), the offset of the bar's foot from the scale bar's lower cap, and 2 px.
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _common as C  # noqa: E402

LABELS = [10.0 + 20.0 * i for i in range(15)]


def read(image, at):
    g = image.astype(int)
    dark = g.max(axis=2) < 90
    colour = (g.max(axis=2) - g.min(axis=2) > 60) & (g[:, :, 0] > g[:, :, 2] + 40)
    H, W = dark.shape
    # scale bar: the column (right half) with the longest unbroken dark run
    best = (0, None, None)
    for c in range(W // 2, W):
        for s, e in C.runs(dark[:, c]):
            if e - s > best[0]:
                best = (e - s, c, (s, e))
    _, sc, (s0, e0) = best

    def cap_row(r_guess):
        rows = []
        for r in range(r_guess - 15, r_guess + 16):
            if 0 <= r < H:
                left = sc
                while left > 0 and dark[r, left - 1]:
                    left -= 1
                if sc - left >= 15:
                    rows.append(r)
        return float(np.mean(rows))

    top_cap, bot_cap = cap_row(s0), cap_row(e0 - 1)
    ypx = lambda r: (bot_cap - r) / (bot_cap - top_cap) * 150.0  # noqa: E731
    # bars
    cols = colour.sum(axis=0) > 40
    bars = [(s, e) for s, e in C.runs(cols) if e - s >= 20]
    foot = []
    out = []
    centres = []
    for s, e in bars:
        w = e - s
        mid = range(s + int(0.3 * w), e - int(0.3 * w))
        tops = [np.nonzero(colour[:, c])[0][0] for c in mid]
        sides = [np.nonzero(colour[:, c])[0][0] for c in (s + int(0.1 * w), e - 1 - int(0.1 * w))]
        bots = [np.nonzero(colour[:, c])[0][-1] for c in mid]
        t, b = float(np.median(tops)), float(np.median(bots))
        cap = max(0.0, float(np.mean(sides)) - t)
        centres.append((s + e - 1) / 2.0)
        foot.append(b)
        out.append((t, cap, b))
    # x ticks: dark vertical marks under the bars
    r_lo = int(np.median(foot)) + 3
    r_hi = min(H, r_lo + 80)
    tick_cols = dark[r_lo:r_hi, :sc - 30].sum(axis=0) > 15
    ticks = [(a + b - 1) / 2.0 for a, b in C.runs(tick_cols) if b - a <= 20]
    if len(ticks) != len(LABELS) or len(bars) != len(LABELS):
        raise RuntimeError(f"{len(ticks)} ticks and {len(bars)} bars for {len(LABELS)} labels")
    xc = C.Cal(ticks, LABELS)
    res = []
    for (t, cap, b), c in zip(out, centres):
        y = ypx(t)
        d = cap + abs(b - bot_cap) + 2.0
        res.append({"x": float(xc.val(c)), "y": y, "lo": ypx(t + d), "hi": ypx(t - d), "px": [c, t],
                    "px_lo": t + d, "px_hi": t - d,
                    "note": f"cylinder cap {cap:.0f} px, foot {b - bot_cap:+.0f} px from the scale bar's lower cap; "
                            f"scale bar caps at rows {top_cap:.1f} and {bot_cap:.1f} (150 counts); x {xc}"})
    return res
