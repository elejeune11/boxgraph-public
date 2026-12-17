"""Shared reading code for Fig. 4 A (PDF p. 8): collective activation of Na channels against V
for coupling strengths lambda = 0 (navy), 2 (green), 4 (black), 10 (cyan, dashed step) and
40 (red, dashed step) (adapted from ref. 40).

The panel is a bitmap embedded at low resolution: rendered at 1000 dpi it is made of blocks of
about 7 px. Every interval is at least a block.

Calibration, from the image:
- the plot box is drawn in light grey (unsaturated, mean under 215): its left and right edges
  are the column bands whose longest run is over 40% of the crop height, its top and bottom the
  row bands whose longest run is over 50% of the width;
- x: short ticks point down from the top edge (columns where the grey continues 5-80 px below
  it), matched in order to -60, -40, -20, 0; the left and right edges stand at the printed
  labels -80 and 20 (the labels are centred under them). A line is fitted through the six;
- y: short ticks point right from the left edge (rows above the bottom edge where the grey
  continues 5-80 px right of it), matched from the bottom to 0, 0.2, ..., 1. A line is fitted;
- the misfit is the largest distance (px) of a tick from its fitted position.

Curves. At each x asked, the pixels of the curve's colour in the columns within 2 px of it are
grouped into vertical runs (gaps of up to 3 px bridged); the topmost run is the curve (the
legend lines, the only other marks of the same colour, lie below every curve at the x read).
The value is the run's middle; its interval is the run itself plus a block and the misfit (on
a steep part the run is long: the curve's thickness measured along y).
"""

import numpy as np

BLOCK = 7.0

COLOURS = {
    "navy": lambda r, g, b: (b - r > 50) & (b - g > 50) & (r < 120),
    "green": lambda r, g, b: (g - r > 50) & (g - b > 20),
    "black": lambda r, g, b: (r + g + b) / 3 < 80,
}


def _runs(v):
    d = np.diff(np.concatenate([[0], np.asarray(v, int), [0]]))
    return list(zip(np.flatnonzero(d == 1).tolist(), np.flatnonzero(d == -1).tolist()))


def _longest(v):
    return max([e - s for s, e in _runs(v)] or [0])


def calibrate(image):
    rgb = image[..., :3].astype(int)
    mean = rgb.mean(axis=2)
    spread = rgb.max(axis=2) - rgb.min(axis=2)
    ink = (mean < 215) & (spread < 40)
    H, W = ink.shape
    colrun = np.array([_longest(ink[:, c]) for c in range(W)])
    cols = np.flatnonzero(colrun > 0.4 * H)
    lefts = cols[cols < W / 2]
    rights = cols[cols > W / 2]
    rowrun = np.array([_longest(ink[k]) for k in range(H)])
    rows = np.flatnonzero(rowrun > 0.5 * W)
    tops = rows[rows < H / 2]
    bots = rows[rows > H / 2]
    l0, l1 = int(lefts.min()), int(lefts.max())
    r0, r1 = int(rights.min()), int(rights.max())
    t1, b0 = int(tops.max()), int(bots.min())
    down = np.zeros(W, int)
    for c in range(W):
        n = 0
        while t1 + 1 + n < H and ink[t1 + 1 + n, c]:
            n += 1
        down[c] = n
    xt = [(s + e - 1) / 2.0 for s, e in _runs((down > 4) & (down < 80)) if s > l1 and e < r0]
    if len(xt) != 4:
        raise RuntimeError(f"x ticks {xt}")
    xpx = [(l0 + l1) / 2.0] + xt + [(r0 + r1) / 2.0]
    xv = [-80, -60, -40, -20, 0, 20]
    right = np.zeros(H, int)
    for k in range(b0):
        n = 0
        while l1 + 1 + n < W and ink[k, l1 + 1 + n]:
            n += 1
        right[k] = n
    yt = [(s + e - 1) / 2.0 for s, e in _runs((right > 4) & (right < 80)) if s > t1 and e < b0]
    if len(yt) != 6:
        raise RuntimeError(f"y ticks {yt}")
    yv = [1.0, 0.8, 0.6, 0.4, 0.2, 0.0]
    bx, ax = np.polyfit(xpx, xv, 1)
    by, ay = np.polyfit(yt, yv, 1)
    mx = float(np.max(np.abs(np.array(xv) - (ax + bx * np.array(xpx))) / abs(bx)))
    my = float(np.max(np.abs(np.array(yv) - (ay + by * np.array(yt))) / abs(by)))
    return dict(rgb=rgb, ax=ax, bx=bx, ay=ay, by=by, mis=max(mx, my), box=(l1, t1, r0, b0))


def read_curve(image, at, colour):
    cal = calibrate(image)
    rgb = cal["rgb"]
    mask = COLOURS[colour](rgb[..., 0], rgb[..., 1], rgb[..., 2])
    l1, t1, r0, b0 = cal["box"]
    mask[:t1 + 1] = False
    mask[b0:] = False
    out = []
    for x in at:
        c = int(round((float(x) - cal["ax"]) / cal["bx"]))
        col = mask[:, c - 2:c + 3].any(axis=1)
        runs = []
        for s, e in _runs(col):
            if runs and s - runs[-1][1] <= 3:
                runs[-1] = (runs[-1][0], e)
            else:
                runs.append((s, e))
        if not runs:
            out.append({"x": float(x), "y": None, "note": f"no {colour} pixels: the curve is hidden here"})
            continue
        s, e = runs[0]
        row = (s + e - 1) / 2.0
        lo_px = s - BLOCK - cal["mis"]
        hi_px = e - 1 + BLOCK + cal["mis"]
        y = cal["ay"] + cal["by"] * row
        out.append({"x": float(x), "y": float(y),
                    "lo": float(cal["ay"] + cal["by"] * hi_px), "hi": float(cal["ay"] + cal["by"] * lo_px),
                    "px": [float(c), row], "px_lo": lo_px, "px_hi": hi_px,
                    "note": f"{colour} run rows {s}-{e - 1} at column {c}"})
    return out
