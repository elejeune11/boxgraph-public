"""Shared reading code for Fig. 3 B (PDF p. 6): normalized peak Na current against membrane
potential, red filled circles (somatic voltage clamp) and black filled circles (axonal Na
channels inactivated), each joined by a dotted line. The black markers are drawn over the red.

The panel is a bitmap embedded at low resolution: rendered at 1800 dpi, the image is made of
blocks of about 12 x 12 px. Every interval below is at least half a block.

Calibration, from the image:
- the y axis is the column band whose longest ink run is over 40% of the crop height, the x axis
  the row band whose longest run is over 50% of the width;
- x ticks point down from the x axis: columns where ink continues 10-200 px below it, grouped
  into runs; the first is the y axis itself. They are matched in order to the printed labels
  -60, -40, -20, 0, 20 and a line is fitted;
- y ticks point left from the y axis: rows above the x axis where the ink continues left of the
  axis for 50-70 px (the tick length; markers reach under 50 px, labels are separated by a gap
  and give longer or shorter runs). Matched from the top to 0.0, -0.5, -1.0 and a line fitted;
- the largest misfit of either fit (px), plus half a block, widens every interval.

Markers. Red: red clearly above green and blue. Black: dark and not red. The marker radius R is
the median, over ink components of each colour, of the largest distance from a component pixel
to the paper (the distance transform), for components whose largest distance is over 20 px.
For each x position asked, the columns within R/2 of it are searched for a disk centre:
- black (complete, on top): the centre maximizing the fraction of a disk of radius R - 2 that is
  black. A position is read when that fraction is over 0.85;
- red (possibly partly hidden by a black marker): the centre maximizing the red fraction of the
  disk among positions whose disk is at least 95% red or black (the red disk may continue under
  the black). A red fraction under 0.15 is a marker hidden behind a black one: not read.
  The interval is the row range of all positions whose red fraction is within 95% of the best
  (90% when under 90% of the disk is visible) and whose disk is at least 95% red or black: how
  far a partly hidden disk could move.
"""

import numpy as np
from scipy import ndimage as ndi
from scipy.signal import fftconvolve

X_LABELS = [-60, -40, -20, 0, 20]
Y_LABELS = [0.0, -0.5, -1.0]
BLOCK = 12.0


def _runs(v):
    d = np.diff(np.concatenate([[0], np.asarray(v, int), [0]]))
    return list(zip(np.flatnonzero(d == 1).tolist(), np.flatnonzero(d == -1).tolist()))


def _longest(v):
    return max([e - s for s, e in _runs(v)] or [0])


def _fit(px, vals):
    b, a = np.polyfit(px, vals, 1)
    mis = float(np.max(np.abs(np.array(vals) - (a + b * np.array(px))) / abs(b)))
    return a, b, mis


def calibrate(image):
    rgb = image[..., :3].astype(float)
    gray = rgb.mean(axis=2)
    red = (rgb[..., 0] > 140) & (rgb[..., 0] - rgb[..., 1] > 60) & (rgb[..., 0] - rgb[..., 2] > 60)
    ink = (gray < 120) & ~red
    H, W = ink.shape
    colrun = np.array([_longest(ink[:, c]) for c in range(W)])
    cols = np.flatnonzero(colrun > 0.4 * H)
    ya0, ya1 = int(cols.min()), int(cols.max())
    rowrun = np.array([_longest(ink[r]) for r in range(H)])
    rows = np.flatnonzero(rowrun > 0.5 * W)
    xa0, xa1 = int(rows.min()), int(rows.max())
    down = np.zeros(W, int)
    for c in range(W):
        n = 0
        while xa1 + 1 + n < H and ink[xa1 + 1 + n, c]:
            n += 1
        down[c] = n
    xt = [(s + e - 1) / 2.0 for s, e in _runs((down > 10) & (down < 200))]
    if len(xt) != len(X_LABELS):
        raise RuntimeError(f"x ticks {xt} do not match labels {X_LABELS}")
    left = np.zeros(H, int)
    for r in range(xa0):
        n = 0
        while ya0 - 1 - n >= 0 and ink[r, ya0 - 1 - n]:
            n += 1
        left[r] = n
    yt = [(s + e - 1) / 2.0 for s, e in _runs((left >= 50) & (left <= 70))]
    if len(yt) != len(Y_LABELS):
        raise RuntimeError(f"y ticks {yt} do not match labels {Y_LABELS}")
    ax, bx, mx = _fit(xt, X_LABELS)
    ay, by, my = _fit(yt, Y_LABELS)
    return dict(red=red, ink=ink, ya0=ya0, ya1=ya1, xa0=xa0, xa1=xa1, ax=ax, bx=bx, ay=ay, by=by,
                mis=max(mx, my), xt=xt, yt=yt)


def _radius(mask):
    lab, n = ndi.label(mask)
    edt = ndi.distance_transform_edt(mask)
    m = ndi.maximum(edt, lab, index=np.arange(1, n + 1))
    m = np.asarray(m)
    return float(np.median(m[m > 20]))


def _disk(r):
    k = int(np.ceil(r))
    yy, xx = np.mgrid[-k:k + 1, -k:k + 1]
    d = ((xx * xx + yy * yy) <= r * r).astype(float)
    return d / d.sum()


def read_series(image, at, colour):
    cal = calibrate(image)
    red, black = cal["red"], cal["ink"]
    # the axis lines (12 px wide) cannot fill a disk, so they stay in the black mask: the marker
    # at -60 mV sits on the y axis. They are left out only for the radius.
    noaxes = black.copy()
    noaxes[:, cal["ya0"]:cal["ya1"] + 1] = False
    noaxes[cal["xa0"]:cal["xa1"] + 1, :] = False
    R = min(_radius(red), _radius(noaxes))
    k = _disk(R - 2)
    fb = fftconvolve(black.astype(float), k, mode="same")
    fr = fftconvolve(red.astype(float), k, mode="same")
    fu = fftconvolve((red | cal["ink"]).astype(float), k, mode="same")
    H, W = black.shape
    err_cal = cal["mis"] + BLOCK / 2
    out = []
    for x in at:
        c = (float(x) - cal["ax"]) / cal["bx"]
        c0, c1 = int(max(c - R / 2, 0)), int(min(c + R / 2, W - 1))
        rows = slice(0, cal["xa0"])
        if colour == "black":
            win = fb[rows, c0:c1 + 1]
            best = float(win.max())
            if best < 0.85:
                out.append({"x": float(x), "y": None, "note": f"no black marker (best disk fill {best:.2f})"})
                continue
            sel = win >= 0.98 * best
        else:
            ok = fu[rows, c0:c1 + 1] >= 0.95
            win = np.where(ok, fr[rows, c0:c1 + 1], 0.0)
            best = float(win.max())
            if best < 0.15:
                out.append({"x": float(x), "y": None,
                            "note": f"red marker hidden behind the black one (visible red fraction {best:.2f})"})
                continue
            sel = win >= (0.95 if best >= 0.9 else 0.9) * best
        rr, cc = np.nonzero(sel)
        w = win[rr, cc]
        row = float((rr * w).sum() / w.sum())
        col = float((cc * w).sum() / w.sum()) + c0
        lo_px = float(rr.min()) - err_cal
        hi_px = float(rr.max()) + err_cal
        y = cal["ay"] + cal["by"] * row
        ya = cal["ay"] + cal["by"] * lo_px
        yb = cal["ay"] + cal["by"] * hi_px
        xr = cal["ax"] + cal["bx"] * col
        note = f"{colour} marker centre at column {col:.0f}, row {row:.0f} (x there {xr:.2f}); disk fill {best:.2f}"
        if colour == "red" and best < 0.9:
            note += "; partly hidden behind a black marker, interval spans the positions it could take"
        out.append({"x": float(x), "y": float(y), "lo": float(min(ya, yb)), "hi": float(max(ya, yb)),
                    "px": [col, row], "px_lo": lo_px, "px_hi": hi_px, "note": note})
    return out
