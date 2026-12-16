"""Fig. 5b (page 8): the average training error of every model, one horizontal black bar per model,
read top to bottom; x of each reading is the bar's position (1 = top), y its length.

Calibration, from the image only (the x axis has labels but no tick marks): the centres of the labels
0, 2, 4 (first text block below the x axis line); a second calibration puts 0 at the centre of the
y axis line and 2, 4 at their labels; the value is the mean of the two and its interval covers both,
plus the misfit and +-2 px for the bar end. Bars: the y axis is the column with most dark ink; a bar is
a run of rows (at least 6 px tall) in which the dark ink continues more than 6 px right of the axis
line; its length is the rightmost dark column of the run's middle row."""
import numpy as np


def _groups(idx, gap):
    out = []
    for i in idx:
        if out and i - out[-1][-1] <= gap:
            out[-1].append(int(i))
        else:
            out.append([int(i)])
    return out


def read(image, at):
    rgb = image[..., :3].astype(int)
    dark = rgb.max(axis=2) < 100
    H, W = dark.shape
    cs = dark.sum(axis=0)
    yax = int(cs.argmax())
    ycols = [c for c in np.nonzero(cs > 0.8 * cs.max())[0] if abs(c - yax) < 20]
    y_l, y_r = min(ycols), max(ycols)
    rs = dark[:, y_r + 5:].sum(axis=1)
    arow = int(rs.argmax())
    arows = [r for r in np.nonzero(rs > 0.8 * rs.max())[0] if abs(r - arow) < 20]
    a_top, a_bot = min(arows), max(arows)
    # labels below the axis
    below = dark[a_bot + 15:, y_l - 80:]
    rr = [g for g in _groups(np.nonzero(below.any(axis=1))[0], 2) if g[-1] - g[0] > 20]
    r0, r1 = rr[0][0] + a_bot + 15, rr[0][-1] + a_bot + 16
    cols = np.nonzero(dark[r0:r1, y_l - 80:].any(axis=0))[0] + y_l - 80
    labs = [(g[0] + g[-1]) / 2.0 for g in _groups(cols, 40)]
    if len(labs) != 3:
        raise ValueError(f"found {len(labs)} x labels")
    fa = np.polyfit(labs, [0.0, 2.0, 4.0], 1)
    fb = np.polyfit([(y_l + y_r) / 2.0] + labs[1:], [0.0, 2.0, 4.0], 1)
    mis = max(float(np.max(np.abs(np.polyval(fa, labs) - [0, 2, 4]))),
              float(np.max(np.abs(np.polyval(fb, [(y_l + y_r) / 2.0] + labs[1:]) - [0, 2, 4]))))
    f = (fa + fb) / 2.0
    # bars
    ext = dark[:a_top - 2, y_r + 1:y_r + 8].all(axis=1)
    bars = [g for g in _groups(np.nonzero(ext)[0], 1) if g[-1] - g[0] >= 5]
    out = []
    for k, g in enumerate(bars):
        mid = (g[0] + g[-1]) // 2
        row = dark[mid, y_r + 1:]
        runs = _groups(np.nonzero(row)[0], 1)
        end = runs[0][-1] + y_r + 1 + 0.5
        v = float(np.polyval(f, end))
        d = 2 * abs(f[0]) + mis + abs(np.polyval(fa, end) - np.polyval(fb, end)) / 2.0
        out.append({"x": float(k + 1), "y": v, "lo": v - d, "hi": v + d, "px": [end, float(mid)],
                    "note": f"bar {k + 1}, rows {g[0]}-{g[-1]}"})
    return out
