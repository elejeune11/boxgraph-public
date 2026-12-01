"""Shared reading code for the grey bar charts with black 95% CI error bars (Figs. 3E, 4C-G, 5B-C, 6A-C).

Calibration: the y axis is the longest dark vertical line in the left half of the crop; its tick
marks are the dark rows crossing a band just left of it; their centres are matched in order (top
to bottom) to the printed tick labels passed by the caller and a straight line is fitted (the
misfit is added to every interval). The x axis (baseline) is the longest dark row in the lower
half.

Bars: grey pixels (neutral, mid-grey) in the row just above the baseline, grouped into column
runs wider than 1/3 of the narrowest expected bar; bars are numbered from the left (x = 1, 2, ...).
A bar's top is the first row from the top in which most columns of its outer quarters (left and
right of the error bar) are grey. The error bar is the black vertical line at the bar's centre:
followed up from the bar top and down through the grey bar while black pixels continue (gaps of
at most 2 rows), which separates it from significance brackets drawn above with a gap. Its ends
are the extreme black rows (the caps). Intervals at 95%: bar top +-3 px (edge blur) plus the
calibration misfit; error-bar ends +-4 px (cap thickness) plus the misfit.
"""
import numpy as np


def _clusters(idx, min_gap=3):
    idx = np.asarray(sorted(idx))
    if idx.size == 0:
        return []
    out, start, prev = [], idx[0], idx[0]
    for i in idx[1:]:
        if i - prev > min_gap:
            out.append((start, prev))
            start = i
        prev = i
    out.append((start, prev))
    return out


def read_bars(img, ylabels, n_bars, band=45, min_width=40, ylog=False):
    img = img.astype(float)
    mx, mn, me = img.max(2), img.min(2), img.mean(2)
    dark = (mx < 100) & (mx - mn < 40)
    grey = (mx - mn < 25) & (me > 95) & (me < 185)
    H, W = dark.shape
    colsum = dark.sum(0)
    cand = [c for c in _clusters(np.where(colsum >= 0.5 * colsum[: W // 2].max())[0]) if c[1] < W / 2]
    yc = max(cand, key=lambda c: colsum[c[0]:c[1] + 1].max())
    rowsum = dark[:, yc[1] + 1:].sum(1)
    cand = [r for r in _clusters(np.where(rowsum >= 0.5 * rowsum[H // 2:].max())[0]) if r[0] > H / 2]
    xr = max(cand, key=lambda r: rowsum[r[0]:r[1] + 1].max())
    sub = dark[: xr[1] + 6, max(0, yc[0] - band): yc[0] - 3]
    yt = [(a + b) / 2 for a, b in _clusters(np.where(sub.sum(1) >= 0.75 * (sub.shape[1]))[0]) if b - a < 40]
    if len(yt) != len(ylabels):
        raise ValueError(f"tick count: y {len(yt)} for {len(ylabels)} labels at rows {yt}")
    labs = np.log10(ylabels) if ylog else np.array(ylabels, float)
    fy = np.polyfit(yt, labs, 1)
    ry = float(np.abs(np.polyval(fy, yt) - labs).max())
    ay = abs(fy[0])
    conv = (lambda r: 10 ** np.polyval(fy, r)) if ylog else (lambda r: float(np.polyval(fy, r)))

    base = xr[0] - 6
    gcols = np.where(grey[base, yc[1] + 5:])[0] + yc[1] + 5
    bars = [(a, b) for a, b in _clusters(gcols, 2) if b - a >= min_width]
    if len(bars) != n_bars:
        raise ValueError(f"found {len(bars)} bars, expected {n_bars}: {bars}")
    out = []
    for k, (a, b) in enumerate(bars, start=1):
        w = b - a
        c = (a + b) / 2
        side = np.r_[np.arange(int(a + 0.1 * w), int(a + 0.3 * w)), np.arange(int(b - 0.3 * w), int(b - 0.1 * w))]
        frac = grey[:, side].mean(1)
        rows = np.where(frac[: base] > 0.5)[0]
        top = None
        for r in rows:                      # first row of a grey run reaching the baseline
            if frac[r: base].mean() > 0.9:
                top = int(r)
                break
        if top is None:
            out.append({"x": float(k), "y": None, "note": "bar top not found"})
            continue
        cc = np.arange(int(c) - 4, int(c) + 5)
        blk = (img[:, cc].max(2) < 80).any(1)
        up = top
        gap = 0
        r = top
        while r > 0:
            r -= 1
            if blk[r]:
                up, gap = r, 0
            else:
                gap += 1
                if gap > 2:
                    break
        dn = top
        gap = 0
        r = top
        while r < base:
            r += 1
            if blk[r]:
                dn, gap = r, 0
            else:
                gap += 1
                if gap > 2:
                    break
        y = conv(top)
        e = 3 * ay + ry
        rec = {"x": float(k), "y": y, "px": [float(c), float(top)]}
        if ylog:
            rec.update({"lo": 10 ** (np.polyval(fy, top) - e), "hi": 10 ** (np.polyval(fy, top) + e)})
        else:
            rec.update({"lo": y - e, "hi": y + e})
        note = f"bar {k}: top at row {top}"
        if up < top - 3:
            hi_v, lo_v = conv(up), conv(dn) if dn > top + 3 else None
            rec.update({"bar_hi": hi_v, "bar_hi_outer": conv(up - 4 - ry / ay)})
            rec["px_lo"] = float(up)
            if lo_v is not None:
                rec.update({"bar_lo": lo_v, "bar_lo_outer": conv(dn + 4 + ry / ay)})
                rec["px_hi"] = float(dn)
            else:
                note += "; lower end hidden, taken as the mirror of the upper"
                lo_m = 2 * y - hi_v
                rec.update({"bar_lo": lo_m, "bar_lo_outer": lo_m - (rec["bar_hi_outer"] - hi_v)})
            note += f"; error bar rows {up}-{dn}"
        else:
            note += "; error bar hidden in the bar edge (at most the edge width)"
        rec["note"] = note
        out.append(rec)
    return out
