"""Shared reading code for this record's model figures (Supplementary Fig. 15 a, b; Fig. 3f; Fig. 4d).

Everything is found in the image: the axis lines, the tick marks (matched to the printed tick labels passed
in by each figure's file), the series by colour, the markers and the bars. Nothing read from the paper's
text enters here except the tick labels and the legend colours' order.
"""
import math

import numpy as np

# legend colours (sampled from the rendered figures: the most common saturated colours)
SERIES_RGB = {
    "rgd": (40, 118, 190),     # 0 (RGD), blue
    "low": (230, 100, 85),     # 75 (low HAVDI), red
    "high": (232, 165, 100),   # 750 (high HAVDI), light orange
}


def _lum(img):
    return img[..., :3].astype(float) @ np.array([0.299, 0.587, 0.114])


def _runs(mask):
    """Contiguous True runs of a 1-D mask, as (start, end) inclusive."""
    m = np.concatenate([[False], np.asarray(mask, bool), [False]])
    d = np.diff(m.astype(int))
    return list(zip(np.where(d == 1)[0], np.where(d == -1)[0] - 1))


def series_mask(img, key, tol=60.0):
    ref = np.array(SERIES_RGB[key], float)
    return np.linalg.norm(img[..., :3].astype(float) - ref, axis=2) < tol


def nonwhite(img):
    a = img[..., :3].astype(float)
    sat = a.max(axis=2) - a.min(axis=2)
    return (_lum(img) < 215) | (sat > 40)


class Axes:
    """Axis lines and tick marks found in the image; linear y, linear or log10 x."""

    def __init__(self, img, ylabels, xlabels, xlog):
        dark = _lum(img) < 90
        h, w = dark.shape
        colsum = dark.sum(axis=0)
        cols = np.where(colsum > 0.6 * colsum.max())[0]
        # the y axis line: the leftmost group of long dark columns
        grp = _runs(np.isin(np.arange(w), cols))[0]
        self.yaxis = grp
        rowsum = dark.sum(axis=1)
        rows = np.where(rowsum > 0.6 * rowsum.max())[0]
        grp = _runs(np.isin(np.arange(h), rows))[-1]
        self.xaxis = grp
        c0 = self.yaxis[0]
        th = self.xaxis[1] - self.xaxis[0] + 1
        # y ticks: short dark segments just left of the y axis line
        band = dark[:, max(c0 - 3 * th, 0):max(c0 - 4, 1)]
        yt = [(a + b) / 2 for a, b in _runs(band.mean(axis=1) > 0.7) if b - a < 3 * th]
        if len(yt) != len(ylabels):
            raise ValueError(f"found {len(yt)} y ticks, expected {len(ylabels)}: {yt}")
        yt = sorted(yt, reverse=True)  # bottom first, matching ascending labels
        self.ya = np.polyfit(yt, [float(v) for v in ylabels], 1)
        self.y_misfit = float(np.max(np.abs(np.polyval(self.ya, yt) - np.array(ylabels, float))))
        # x ticks: short dark segments just below the x axis line
        r1 = self.xaxis[1]
        # (markers drawn over the axis can cover the top of a tick, so the band starts a little lower)
        band = dark[r1 + th + 4:min(r1 + 3 * th, h), :]
        xt = [(a + b) / 2 for a, b in _runs(band.mean(axis=0) > 0.7) if b - a < 3 * th and a >= c0 - 2]
        if len(xt) != len(xlabels):
            raise ValueError(f"found {len(xt)} x ticks, expected {len(xlabels)}: {xt}")
        xt = sorted(xt)
        self.xticks = xt
        self.xlog = xlog
        xv = [math.log10(float(v)) if xlog else float(v) for v in xlabels]
        self.xa = np.polyfit(xv, xt, 1)
        self.x_misfit_px = float(np.max(np.abs(np.polyval(self.xa, xv) - np.array(xt))))
        self.line = th

    def col(self, x):
        return float(np.polyval(self.xa, math.log10(x) if self.xlog else x))

    def val(self, row):
        return float(np.polyval(self.ya, row))


def read_markers(img, at, key, ylabels, xlabels):
    """Filled circular markers of one series at the given x positions (log10 x axis)."""
    ax = Axes(img, ylabels, xlabels, xlog=True)
    S_all = series_mask(img, key)
    N_all = nonwhite(img)
    out = []
    strips = []
    for x in at:
        c = int(round(ax.col(x)))
        S = S_all[:, c - 3:c + 4].mean(axis=1) > 0.5
        N = N_all[:, c - 3:c + 4].mean(axis=1) > 0.5
        strips.append((x, c, S, N))
    # marker diameter: the longest series run at the read positions (a fully visible marker)
    lens = sorted(b - a + 1 for _, _, S, _ in strips for a, b in _runs(S))
    diam = float(np.percentile(lens, 90)) if lens else 0.0
    r = diam / 2
    tol = 2.0
    for x, c, S, N in strips:
        sr = [(a, b) for a, b in _runs(S) if b - a + 1 >= 0.25 * diam]
        if not sr:
            # hidden: its centre lies where a whole marker fits inside the one patch of other marks covering
            # this column; read only when exactly one such patch exists and it is no bigger than two markers
            cand = [(a, b) for a, b in _runs(N) if diam - 2 * tol <= b - a + 1 <= 2 * diam
                    and not (a <= ax.xaxis[0] and ax.xaxis[1] <= b)]
            if len(cand) != 1:
                out.append({"x": x, "y": None, "note": "marker of this series hidden, and what covers it is ambiguous"})
                continue
            n0, n1 = cand[0]
            lo_c, hi_c = n0 + r - tol, n1 - r + tol
            if hi_c < lo_c:
                lo_c, hi_c = hi_c, lo_c
            cy = (lo_c + hi_c) / 2
            out.append({"x": x, "y": ax.val(cy), "lo": ax.val(hi_c + 1) - ax.y_misfit,
                        "hi": ax.val(lo_c - 1) + ax.y_misfit, "px": [c, cy], "px_lo": lo_c - 1, "px_hi": hi_c + 1,
                        "note": "marker hidden under another series' marker: centre bounded by the covering marks"})
            continue
        s0, s1 = max(sr, key=lambda t: t[1] - t[0])
        n0, n1 = next((a, b) for a, b in _runs(N) if a <= s0 and s1 <= b)
        lo_c = max(n0 + r, s1 - r) - tol
        hi_c = min(n1 - r, s0 + r) + tol
        note = "marker fully visible"
        if s1 - s0 + 1 > diam + 2 * tol:  # a steep line of the same series runs on in the strip
            lo_c, hi_c = s0 + r - tol, s1 - r + tol
            note = "marker joined by its own line in the strip"
        elif s1 - s0 + 1 < diam - 4 * tol:
            note = "marker partly covered by another series: centre bounded by the covering marks"
        if hi_c < lo_c:
            lo_c, hi_c = hi_c, lo_c
        cy = (lo_c + hi_c) / 2
        # interval: the centre's range in rows, plus the axis calibration misfit
        v_lo, v_hi = ax.val(hi_c + 1), ax.val(lo_c - 1)
        y = ax.val(cy)
        out.append({"x": x, "y": y, "lo": v_lo - ax.y_misfit, "hi": v_hi + ax.y_misfit,
                    "px": [c, cy], "px_lo": lo_c - 1, "px_hi": hi_c + 1, "note": note})
    return out


def bars(img, at, which, ylabels, xlabels):
    """Bar of series `which` ('rgd', 'low', 'high') in each group; groups are the x ticks, whose printed
    labels are `xlabels` (categories), read at the `at` positions (values among the labels)."""
    ax = Axes(img, ylabels, [float(v) for v in range(len(xlabels))], xlog=False)
    order = ["rgd", "low", "high"]
    lum = _lum(img)
    nw = nonwhite(img)
    r0 = ax.xaxis[0]
    # bar centres in the rightmost group, where all three bars are tall, give the spacing within a group
    band = slice(r0 - 40, r0 - 15)
    centres = {}
    for k in order:
        m = series_mask(img, k)[band, :].mean(axis=0) > 0.6
        rs = [(a, b) for a, b in _runs(m) if a > ax.xticks[-1] - 0.6 * (ax.xticks[-1] - ax.xticks[-2])]
        a, b = max(rs, key=lambda t: t[1] - t[0])
        centres[k] = ((a + b) / 2, b - a + 1)
    width = centres["rgd"][1]
    offs = {k: centres[k][0] - ax.xticks[-1] for k in order}
    hw = max(int(width / 4), 3)
    dark = lum < 70  # the black outlines (the blue fill is darker than the other fills but not this dark)

    def top_of(c):
        col_nw = nw[:, c - hw:c + hw + 1].mean(axis=1) > 0.5
        t = r0  # go up from the top of the x axis line through the bar until the first white row
        while t > 0 and col_nw[t - 1]:
            t -= 1
        return t

    # thickness of a bar's top outline, measured on the tallest bar (RGD, rightmost group)
    c_ref = int(round(ax.xticks[-1] + offs["rgd"]))
    t_ref = top_of(c_ref)
    col_dark = dark[:, c_ref - hw:c_ref + hw + 1].mean(axis=1) > 0.5
    b = t_ref
    while col_dark[b + 1]:
        b += 1
    th = b - t_ref + 1
    # top of the axis line where there is no bar: midway between the first two groups
    t_axis = top_of(int(round((ax.xticks[0] + ax.xticks[1]) / 2)))
    out = []
    for x in at:
        g = min(range(len(xlabels)), key=lambda i: abs(float(xlabels[i]) - x))
        c = int(round(ax.xticks[g] + offs[which]))
        t = top_of(c)
        if t < t_axis - th / 2:
            cy = t + th / 2  # the bar's edge runs through the middle of its outline
            lo_r, hi_r = t - 1, t + th + 1
            note = "bar top: middle of its outline"
        else:  # nothing drawn above the axis line: the bar is at zero height, or lower than one outline
            cy = (ax.xaxis[0] + ax.xaxis[1]) / 2
            lo_r, hi_r = t_axis - th, ax.xaxis[1] + 1
            note = "no bar visible above the axis line: between the axis and one outline thickness above it"
        out.append({"x": x, "y": ax.val(cy), "lo": ax.val(hi_r) - ax.y_misfit, "hi": ax.val(lo_r) + ax.y_misfit,
                    "px": [c, cy], "px_lo": lo_r, "px_hi": hi_r, "note": note})
    return out
