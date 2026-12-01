"""Shared reading code for the coloured line plots of measured RMC with same-colour error bars
(Figs. 3F, 3G, 4H, 4I, 5D): one series (cell line) per reading, one point per category.

Calibration: the plot is a box. Its left side is the longest dark column in the left half, its
bottom the longest dark row in the lower half. The y tick marks are the dark rows crossing a band
just left of the box; their centres are matched in order (top to bottom) to the printed labels
passed by the caller and a straight line is fitted (in log10 for a log axis); the misfit is added to
every interval. The category positions are the tick marks below the box (dark columns crossing a
band under the bottom side), numbered 1, 2, ... from the left.

Series: a pixel belongs to the series when its chromatic part (pixel minus its grey level) points
the way the series colour's does (cosine >= 0.93) and is strong enough; for the black series, dark
neutral pixels (and, for its thin error bars only, any neutral pixel clearly darker than the paper).
This keeps light anti-aliased error bars. At each category column the marker is the longest run of
rows in which the series fills at least 55% of a window of +-0.6 marker diameters around the column,
and the run must be at least 0.45 marker diameters tall (error-bar caps, thin bars and connecting
lines do not qualify). Its value is the run's middle row, +-3 px plus the calibration misfit. The
error bar is the series in a +-4 px strip at the marker's column, followed up and down from the
marker while it continues (gaps up to 8 px, where another series crosses); its ends are the caps,
+-4 px plus misfit; an end not found is taken as the mirror of the other, and a bar inside the
marker as at most the marker. A marker hidden under another series' marker gives no point at that
category (listed in figures.md).
"""
import numpy as np

WHITE = 255.0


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


def classify(img, palette, tol=45.0):
    p = img.astype(float)
    names = list(palette)
    res_all, alpha_all = [], []
    for name in names:
        d = np.array(palette[name], float) - WHITE
        alpha = ((p - WHITE) @ d) / (d @ d)
        a = np.clip(alpha, 0, 1.3)
        res_all.append(np.linalg.norm(p - (WHITE + a[..., None] * d), axis=2))
        alpha_all.append(alpha)
    res_all, alpha_all = np.array(res_all), np.array(alpha_all)
    k = res_all.argmin(0)
    ok = (np.take_along_axis(res_all, k[None], 0)[0] < tol) & (np.take_along_axis(alpha_all, k[None], 0)[0] >= 0.5)
    return np.where(ok, k, -1), names


def hue_mask(img, color, cos_min=0.93, sat_min=40, loose=False):
    """Pixels of the series' hue: the chromatic part (pixel minus its grey level) points the way the
    colour's does (cosine >= cos_min) and is strong enough; this keeps light anti-aliased error bars
    and darker overlaps. For black: dark and neutral pixels (for thin error bars, `loose`: any
    neutral pixel clearly darker than the paper)."""
    p = img.astype(float)
    c = np.array(color, float)
    if c.max() < 60:
        return (p.max(2) < (170 if loose else 110)) & (p.max(2) - p.min(2) < (40 if loose else 50))
    pc = p - p.mean(2, keepdims=True)
    cc = c - c.mean()
    norm = np.linalg.norm(pc, axis=2)
    cos = (pc @ cc) / (norm * np.linalg.norm(cc) + 1e-9)
    return (cos >= cos_min) & (norm >= sat_min)


def read_series(img, ylabels, n_cat, palette, target, marker_px, ylog=False, band=45):
    img = img.astype(float)
    mx, mn = img.max(2), img.min(2)
    dark = (mx < 100) & (mx - mn < 40)
    H, W = dark.shape
    colsum = dark.sum(0)
    cand = [c for c in _clusters(np.where(colsum >= 0.6 * colsum[: W // 2].max())[0]) if c[1] < W / 2]
    yc = max(cand, key=lambda c: colsum[c[0]:c[1] + 1].max())
    rowsum = dark.sum(1)
    cand = [r for r in _clusters(np.where(rowsum >= 0.6 * rowsum[H // 2:].max())[0]) if r[0] > H / 2]
    xr = max(cand, key=lambda r: rowsum[r[0]:r[1] + 1].max())
    sub = dark[:, max(0, yc[0] - band): yc[0] - 3]
    yt = [(a + b) / 2 for a, b in _clusters(np.where(sub.sum(1) >= 0.75 * sub.shape[1])[0]) if b - a < 40]
    if len(yt) != len(ylabels):
        raise ValueError(f"y ticks {len(yt)} for {len(ylabels)} labels at rows {yt}")
    labs = np.log10(ylabels) if ylog else np.array(ylabels, float)
    fy = np.polyfit(yt, labs, 1)
    ry = float(np.abs(np.polyval(fy, yt) - labs).max())
    ay = abs(fy[0])
    conv = (lambda r: float(10 ** np.polyval(fy, r))) if ylog else (lambda r: float(np.polyval(fy, r)))
    sub = dark[xr[1] + 3: xr[1] + 3 + band, :]
    xt = [(a + b) / 2 for a, b in _clusters(np.where(sub.sum(0) >= 0.75 * band)[0]) if b - a < 40 and a > yc[1] + 5]
    if len(xt) != n_cat:
        raise ValueError(f"category ticks {len(xt)} for {n_cat}: {xt}")
    m = hue_mask(img, palette[target])
    m[:, : yc[1] + 3] = False
    m[xr[0] - 3:, :] = False
    m[: int(yt[0]) - 3, :] = False   # nothing is plotted above the top tick (the box's top side and the title)
    half = int(0.6 * marker_px)
    out = []
    for k, c in enumerate(xt, start=1):
        c = int(round(c))
        win = m[:, c - half: c + half + 1]
        full = win.mean(1) >= 0.55
        runs = _clusters(np.where(full)[0], 1)
        runs = [r for r in runs if r[1] - r[0] + 1 >= 0.45 * marker_px]   # error-bar caps are thinner
        if not runs:
            continue   # marker hidden under another series' marker: no point at this category (figures.md)
        r0, r1 = max(runs, key=lambda r: r[1] - r[0])
        row = (r0 + r1) / 2
        e = 3 * ay + ry
        y = conv(row)
        rec = {"x": float(k), "y": y, "px": [float(c), float(row)]}
        if ylog:
            rec.update({"lo": float(10 ** (np.polyval(fy, row) - e)), "hi": float(10 ** (np.polyval(fy, row) + e))})
        else:
            rec.update({"lo": y - e, "hi": y + e})
        mb = hue_mask(img[:, c - 4: c + 5], palette[target], loose=True)
        mb[xr[0] - 3:, :] = False
        mb[: int(yt[0]) - 3, :] = False
        strip = mb.any(1)
        up, gap, r = r0, 0, r0
        while r > 0:
            r -= 1
            if strip[r]:
                up, gap = r, 0
            else:
                gap += 1
                if gap > 8:
                    break
        dn, gap, r = r1, 0, r1
        while r < H - 1:
            r += 1
            if strip[r]:
                dn, gap = r, 0
            else:
                gap += 1
                if gap > 8:
                    break
        note = f"category {k}: marker rows {r0}-{r1}"
        pad = 4 + ry / ay
        if up < r0 - 3:
            rec.update({"bar_hi": conv(up), "bar_hi_outer": conv(up - pad), "px_lo": float(up)})
        if dn > r1 + 3:
            rec.update({"bar_lo": conv(dn), "bar_lo_outer": conv(dn + pad), "px_hi": float(dn)})
        if "bar_hi" in rec and "bar_lo" not in rec:
            rec.update({"bar_lo": 2 * y - rec["bar_hi"], "bar_lo_outer": 2 * y - rec["bar_hi_outer"]})
            note += "; lower end hidden, taken as the mirror of the upper"
        elif "bar_lo" in rec and "bar_hi" not in rec:
            rec.update({"bar_hi": 2 * y - rec["bar_lo"], "bar_hi_outer": 2 * y - rec["bar_lo_outer"]})
            note += "; upper end hidden, taken as the mirror of the lower"
        elif "bar_lo" not in rec:
            rec.update({"bar_lo": conv(r1), "bar_hi": conv(r0), "bar_lo_outer": conv(r1 + pad), "bar_hi_outer": conv(r0 - pad)})
            note += "; error bar hidden in the marker: at most the marker"
        rec["note"] = note
        out.append(rec)
    return out
