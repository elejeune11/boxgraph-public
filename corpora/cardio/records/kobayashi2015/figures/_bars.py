"""Shared reading code for the 2-D bar charts of kobayashi2015: Fig. 2 (PDF p. 5; CFR and IMR, women vs
men) and Fig. 3 (PDF p. 5; resting and hyperemic Tmn, women vs men). The bars carry no error bars.

The panels are raster images embedded in the PDF (rendered at 1200 dpi, one image pixel is a block of
a few page pixels). Everything below comes from the image; the only numbers typed in are the printed
y tick labels, passed by the caller.

Calibration
  ink       axis lines and ticks are grey, unsaturated: gray < 220 and (max - min channel) < 40.
  y axis    the leftmost group of columns with axis ink over 40% of the crop height.
  x axis    the lowest group of rows with axis ink over 50% of the crop width.
  y ticks   for each row, the length of the ink run standing left of the y axis; rows whose run is at
            least 0.6 of the longest are tick rows, grouped (each group's middle row is the tick),
            matched bottom to top to the printed labels; straight-line fit, largest misfit reported.
Bars
  bar ink   saturated colour (max - min channel > 50, the red and blue fills and their light top
            bevels) or dark text inside the bar (gray < 100).
  columns   in the row 3 tick-thicknesses above the x axis, the coloured columns right of the y axis
            are grouped into runs (a run can hold two touching bars, as in Fig. 3).
  tops      for each column of a run, the bar's top is found by climbing from that row while the
            pixel is bar ink, bridging gaps up to 1% of the crop height; the profile of tops along
            the run is median filtered and split where it jumps by more than 2% of the crop height;
            each piece at least 8% of the plot width is one bar. The k-th bar from the left is
            position k (left to right as the caller names them).
  value     the median top of the piece's central half (columns with the bracket stems or text
            reaching above the bar drop out by the median), +- (the edge blur + misfit + the spread
            (IQR) of the column tops), where the edge blur is the tick thickness.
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


def calibrate(image, labels):
    im = image[..., :3].astype(int)
    g = im.mean(axis=2)
    sat = im.max(axis=2) - im.min(axis=2)
    ink = (g < 220) & (sat < 40)
    H, W = ink.shape
    yc = _groups(np.flatnonzero(ink.sum(0) > 0.4 * H))[0]
    xr = _groups(np.flatnonzero(ink.sum(1) > 0.5 * W))[-1]
    left = np.zeros(H, int)
    for r in range(H):
        n = 0
        while yc[0] - 1 - n >= 0 and ink[r, yc[0] - 1 - n]:
            n += 1
        left[r] = n
    big = left >= 0.6 * left.max()
    tg = _groups(np.flatnonzero(big))
    yt = sorted([float(np.mean(t)) for t in tg], reverse=True)
    if len(yt) != len(labels):
        raise ValueError(f"y axis: {len(yt)} ticks for {len(labels)} labels: {yt}")
    b, a = np.polyfit(np.array(yt), np.array(labels, float), 1)
    mis = float(np.max(np.abs((np.array(labels, float) - a) / b - np.array(yt))))
    thick = float(np.median([len(t) for t in tg]))
    return {"g": g, "sat": sat, "yc": yc, "xr": xr, "a": a, "b": b, "mis": mis, "thick": thick,
            "ticks": yt, "H": H, "W": W}


def _medfilt(v, k):
    h = k // 2
    return np.array([np.median(v[max(i - h, 0): i + h + 1]) for i in range(len(v))])


def read_bars(image, labels, names):
    cal = calibrate(image, labels)
    g, sat, a, b, mis, thick, H, W = (cal[k] for k in ("g", "sat", "a", "b", "mis", "thick", "H", "W"))
    barink = (sat > 50) | (g < 100)
    row = int(cal["xr"][0] - 3 * thick)
    colored = sat[row] > 50
    colored[: cal["yc"][-1] + 1] = False
    runs = [r for r in _groups(np.flatnonzero(colored)) if len(r) > 0.04 * W]
    maxgap = int(0.01 * H)
    pieces = []
    for run in runs:
        tops = []
        for c in run:
            r, last, gap = row, row, 0
            while r > 0:
                r -= 1
                if barink[r, c]:
                    last, gap = r, 0
                else:
                    gap += 1
                    if gap > maxgap:
                        break
            tops.append(last)
        sm = _medfilt(np.array(tops, float), 31)
        cuts = [0] + [i for i in range(1, len(sm)) if abs(sm[i] - sm[i - 1]) > 0.02 * H] + [len(sm)]
        for i0, i1 in zip(cuts[:-1], cuts[1:]):
            if i1 - i0 < 0.08 * (W - cal["yc"][-1]):
                continue
            q = (i1 - i0) // 4
            sel = np.array(tops[i0 + q: i1 - q], float)
            pieces.append((run[i0], run[i1 - 1], sel))
    pieces.sort(key=lambda p: p[0])
    if len(pieces) != len(names):
        raise ValueError(f"{len(pieces)} bars found for {len(names)} names: {[(p[0], p[1]) for p in pieces]}")
    out = []
    for k, (name, (c0, c1, sel)) in enumerate(zip(names, pieces), start=1):
        top = float(np.median(sel))
        iqr = float(np.percentile(sel, 75) - np.percentile(sel, 25))
        h = thick + mis + iqr
        y = a + b * top
        out.append({"x": float(k), "y": float(y), "lo": float(a + b * (top + h)), "hi": float(a + b * (top - h)),
                    "px": [float((c0 + c1) / 2.0), top], "px_lo": top - h, "px_hi": top + h,
                    "note": f"{name}: bar columns {c0}-{c1}, top row {top:.0f} (IQR {iqr:.0f} px); "
                            f"{len(cal['ticks'])} ticks, misfit {mis:.1f} px, edge {thick:.0f} px"})
    return out
