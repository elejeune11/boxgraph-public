"""Fig. 5A (PDF p. 11): traction strain energy of single U251 cells on alpha-CD44 mAb-coated PAGs,
control and CD44 KO (black dots, one per cell, log y axis), with a red horizontal line and red
whiskers per group. Read here: the red line (x = 1 control, 2 CD44 KO) and its whisker ends.

Calibration: the y axis is the longest dark vertical line in the left half; its ticks (dark rows
crossing a band left of it) are matched top to bottom to 10, 1, 0.1, 0.01, 0.001, 0.0001 and log10(y)
is fitted against the row (misfit added to every interval). The group columns are the tick marks
below the x axis, left to right.
Red: R > 150, G < 110, B < 110. In a window of +-35% of the group spacing around each group column
the red line is the row with the most red pixels (the median line is the widest red mark); its value
+-3 px plus misfit. The whiskers are the red pixels in a +-5 px strip at the group column followed
up and down from the line (gaps up to 6 px); their ends are returned as the bar ends (what they show
is not stated). A group without red whiskers returns the line only.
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


def read(image, at):
    img = image.astype(float)
    mx, mn = img.max(2), img.min(2)
    dark = (mx < 100) & (mx - mn < 40)
    H, W = dark.shape
    colsum = dark.sum(0)
    cand = [c for c in _clusters(np.where(colsum >= 0.6 * colsum[: W // 2].max())[0]) if c[1] < W / 2]
    yc = max(cand, key=lambda c: colsum[c[0]:c[1] + 1].max())
    rowsum = dark.sum(1)
    cand = [r for r in _clusters(np.where(rowsum >= 0.6 * rowsum[H // 2:].max())[0]) if r[0] > H / 2]
    xr = max(cand, key=lambda r: rowsum[r[0]:r[1] + 1].max())
    band = 40
    sub = dark[:, max(0, yc[0] - band): yc[0] - 3]
    yt = [(a + b) / 2 for a, b in _clusters(np.where(sub.sum(1) >= 0.75 * sub.shape[1])[0]) if b - a < 40]
    labs = np.log10([10, 1, 0.1, 0.01, 0.001, 0.0001])
    if len(yt) != len(labs):
        raise ValueError(f"y ticks {yt}")
    fy = np.polyfit(yt, labs, 1)
    ry = float(np.abs(np.polyval(fy, yt) - labs).max())
    sub = dark[xr[1] + 3: xr[1] + 3 + band, :]
    xt = [(a + b) / 2 for a, b in _clusters(np.where(sub.sum(0) >= 0.75 * band)[0]) if b - a < 40 and a > yc[1] + 5]
    if len(xt) != 2:
        raise ValueError(f"group ticks {xt}")
    red = (img[..., 0] > 150) & (img[..., 1] < 110) & (img[..., 2] < 110)
    red[xr[0] - 3:, :] = False
    sp = xt[1] - xt[0]
    out = []
    for k, c in enumerate(xt, start=1):
        c = int(round(c))
        h = int(0.35 * sp)
        cnt = red[:, c - h: c + h + 1].sum(1)
        row = int(np.argmax(cnt))
        e = 3 * abs(fy[0]) + ry
        y = float(10 ** np.polyval(fy, row))
        rec = {"x": float(k), "y": y, "lo": float(10 ** (np.polyval(fy, row) - e)), "hi": float(10 ** (np.polyval(fy, row) + e)),
               "px": [float(c), float(row)]}
        strip = red[:, c - 5: c + 6].any(1)
        up, gap, r = row, 0, row
        while r > 0:
            r -= 1
            if strip[r]:
                up, gap = r, 0
            else:
                gap += 1
                if gap > 6:
                    break
        dn, gap, r = row, 0, row
        while r < H - 1:
            r += 1
            if strip[r]:
                dn, gap = r, 0
            else:
                gap += 1
                if gap > 6:
                    break
        note = f"group {k}: red line at row {row} ({cnt[row]} red px)"
        if up < row - 8 and dn > row + 8:
            pad = 4 * abs(fy[0]) + ry
            rec.update({"bar_hi": float(10 ** np.polyval(fy, up)), "bar_lo": float(10 ** np.polyval(fy, dn)),
                        "bar_hi_outer": float(10 ** (np.polyval(fy, up) + pad)), "bar_lo_outer": float(10 ** (np.polyval(fy, dn) - pad)),
                        "px_lo": float(up), "px_hi": float(dn)})
            note += f"; red whiskers rows {up}-{dn}"
        else:
            note += "; no red whiskers found"
        rec["note"] = note
        out.append(rec)
    return out
