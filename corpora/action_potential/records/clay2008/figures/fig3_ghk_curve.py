"""Fig. 3: the curve labelled GHK[(V-E_K)] (the paper's fit), read at given potentials.

Calibration exactly as in fig3_ik.py (abscissa = longest dark row, V = 0 axis = longest dark column,
x ticks every 25 mV from the labels -100 and -50, y ticks 2, 4, 6 right of the vertical axis).
At a potential above E_K both drawn lines lie above the abscissa and the GHK curve is the upper one:
in that column the dark runs between the abscissa and the top of the plot are listed from the bottom
up, text runs (taller than 4 px) and runs of the filled circles are dropped, and the curve is the run
just above the straight (V - E_K) line, i.e. the second thin run above the abscissa. The value is the
middle of that run; its interval is half the run's height plus 1 px and the calibration misfit.
Positions are chosen clear of the circles, labels and the leader line.
"""
import numpy as np


def _group(idx):
    groups = []
    for c in idx:
        if groups and c - groups[-1][-1] <= 1:
            groups[-1].append(c)
        else:
            groups.append([c])
    return np.array([np.mean(g) for g in groups])


def _fit(px, val):
    a, b = np.polyfit(px, val, 1)
    mis = float(np.max(np.abs(np.polyval([a, b], px) - val)))
    return a, b, mis


def _runs(col):
    out, r, H = [], 0, len(col)
    while r < H:
        if col[r]:
            s = r
            while r < H and col[r]:
                r += 1
            out.append((s, r - 1))
        else:
            r += 1
    return out


def read(image, at):
    gray = image.astype(float).mean(axis=2)
    dark = gray < 140
    H, W = dark.shape
    axis_row = int(np.argmax(dark.sum(axis=1)))
    axis_col = int(np.argmax(dark.sum(axis=0)))
    xc = [c for c in range(3, W - 3)
          if dark[axis_row - 4:axis_row, c].all() and not dark[axis_row - 4:axis_row, c - 2].any()
          and not dark[axis_row - 4:axis_row, c + 2].any()]
    xc = [c for c in _group(xc) if abs(c - axis_col) > 2]
    tx = np.array(sorted(xc + [float(axis_col)]))
    s = float(np.median(np.diff(tx)))
    xl = np.round((tx - axis_col) / s) * 25.0
    ax, bx, misx = _fit(tx, xl)
    yr = [r for r in range(H) if r != axis_row and dark[r, axis_col + 1:axis_col + 6].all()]
    ty = np.array(sorted(_group(yr).tolist() + [float(axis_row)]))
    sy = float(np.median(np.diff(ty)))
    yl = np.round((axis_row - ty) / sy) * 2.0
    ay, by, misy = _fit(ty, yl)
    res = []
    for x in at:
        c = int(round((x - bx) / ax))
        runs = [(a, b) for a, b in _runs(dark[:axis_row - 1, c]) if b - a + 1 <= 6]
        runs.sort(key=lambda ab: -ab[0])  # bottom first
        if len(runs) < 2:
            res.append({"x": x, "y": None, "note": f"fewer than two thin runs above the abscissa: {runs}"})
            continue
        # left of the vertical axis the curve's label lies above it: take the second run from the bottom
        # (the first is the straight line); right of it the line's label lies below: take the topmost run
        a, b = runs[1] if c < axis_col else runs[-1]
        r = 0.5 * (a + b)
        y = ay * r + by
        e = (0.5 * (b - a + 1) + 1.0) * abs(ay) + misy
        res.append({"x": x, "y": float(y), "lo": float(y - e), "hi": float(y + e), "px": [float(c), float(r)],
                    "note": f"run rows {a}-{b}"})
    return res
