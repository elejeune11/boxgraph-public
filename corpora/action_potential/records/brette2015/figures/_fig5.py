"""Shared reading code for Fig. 5 D, E and F (PDF p. 10, adapted from ref. 31): plots in a dark
grey box with short ticks pointing inward from all four sides.

The panels are bitmaps embedded at low resolution: rendered at 2100 dpi they are made of
blocks of about 14 px. Every interval is at least half a block.

Calibration, from the image (box ink: mean grey level under 110 and channels within 40 of each
other, so the coloured curves are not ink):
- the box: the column bands whose longest ink run is over 40% of the crop height (left, right)
  and the row bands whose longest run is over 50% of the width (top, bottom);
- x ticks: the ticks are only 1-2 blocks long and not always drawn on both edges. Candidates
  are columns (runs at most 2 blocks wide) where the ink continues 5-60 px inward from the
  bottom or the top edge, merged within 10 px. Of these, the n (the number of tick values
  given) that form an evenly spaced row, every one within 8 px of it, with the smallest
  residual, are the ticks: a curve or line touching an edge is off that row. They are
  matched in order to the tick values given (the printed labels and the evenly spaced
  unlabelled ticks between them), and the box edges to their values where a label stands at
  them;
- y ticks: the same with rows, from the left and the right edges;
- a straight line is fitted on each axis; the misfit is the largest distance (px) of a tick
  from its fitted position.

Readers:
- curve: at each x asked, the pixels of the curve's colour in the columns within 3 px are
  grouped into vertical runs (gaps up to 4 px bridged); the topmost (or bottommost) run is the
  curve. The value is the run's middle, read to the run itself plus half a block and the
  misfit;
- dots: black filled disks: groups of ink more than 0.6 of the largest ink distance
  (distance transform) from the paper; the lines are thinner than that, the disks are not, and the cores of touching disks stay apart.
  The centre is the group's centroid, read to half a block and the misfit in each direction;
- level: a dashed horizontal line: in the 61 columns around x, the rows where box ink (dark,
  unsaturated) covers over 25% of them, grouped into runs of under 30 px; the n-th run from the
  top is the line. Its middle is the value.
"""

import numpy as np
from scipy import ndimage as ndi

BLOCK = 14.0

COLOURS = {
    "red": lambda r, g, b: (r > 170) & (r - g > 70) & (r - b > 70),
    "green": lambda r, g, b: (g - r > 40) & (g - b > 15),
    "blue": lambda r, g, b: (b - r > 60) & (b - g > 40),
}


def _runs(v):
    d = np.diff(np.concatenate([[0], np.asarray(v, int), [0]]))
    return list(zip(np.flatnonzero(d == 1).tolist(), np.flatnonzero(d == -1).tolist()))


def _longest(v):
    return max([e - s for s, e in _runs(v)] or [0])


def _inward(ink, line, start, step, n_max, axis):
    """Length of the ink run from `start` going `step` (+1/-1), for each line of the other axis."""
    L = ink.shape[1 - axis]
    out = np.zeros(L, int)
    for i in range(L):
        n = 0
        k = start
        while 0 <= k < ink.shape[axis] and n < n_max + 1:
            v = ink[k, i] if axis == 0 else ink[i, k]
            if not v:
                break
            n += 1
            k += step
        out[i] = n
    return out


def _ticks(a, b, n, tol=8.0):
    """Tick candidates: runs of 1-2 blocks' width where an inward run (a from one edge, b from the
    other) is 5-60 px long; those within 10 px of each other are merged. The ticks are the n
    candidates forming an evenly spaced row (every one within tol px of p0 + m d), the row with
    the smallest residual."""
    c = sorted((s + e - 1) / 2.0 for v in (a, b) for s, e in _runs((v >= 5) & (v <= 60)) if e - s <= 2 * BLOCK + 2)
    merged = []
    for p in c:
        if merged and p - merged[-1][-1] <= 10:
            merged[-1].append(p)
        else:
            merged.append([p])
    cands = [float(np.mean(m)) for m in merged]
    best = None
    for i, p0 in enumerate(cands):
        for p1 in cands[i + 1:]:
            d = p1 - p0
            pts = []
            for m in range(n):
                q = min(cands, key=lambda t: abs(t - (p0 + m * d)))
                if abs(q - (p0 + m * d)) > tol:
                    break
                pts.append(q)
            if len(pts) == n:
                res = float(np.sum((np.array(pts) - (p0 + d * np.arange(n))) ** 2))
                if best is None or res < best[0]:
                    best = (res, pts)
    return best[1] if best else cands


def calibrate(image, xticks, yticks, xedges=(None, None), yedges=(None, None)):
    """xticks: values of the x ticks, left to right; yticks: values of the y ticks, top to
    bottom; xedges = (left, right), yedges = (top, bottom): values printed at the box edges or
    None."""
    rgb = image[..., :3].astype(int)
    mean = rgb.mean(axis=2)
    spread = rgb.max(axis=2) - rgb.min(axis=2)
    ink = (mean < 110) & (spread < 40)
    H, W = ink.shape
    colrun = np.array([_longest(ink[:, c]) for c in range(W)])
    cols = _runs(colrun > 0.4 * H)
    rowrun = np.array([_longest(ink[k]) for k in range(H)])
    rows = _runs(rowrun > 0.5 * W)
    (l0, l1), (r0, r1) = cols[0], cols[-1]
    (t0, t1), (b0, b1) = rows[0], rows[-1]
    up = _inward(ink, None, b0 - 1, -1, 60, 0)
    dn = _inward(ink, None, t1, 1, 60, 0)
    up[: l1 + 3] = 0
    up[r0 - 3:] = 0
    dn[: l1 + 3] = 0
    dn[r0 - 3:] = 0
    xt = _ticks(up, dn, len(xticks))
    rt = _inward(ink, None, l1, 1, 60, 1)
    lt = _inward(ink, None, r0 - 1, -1, 60, 1)
    rt[: t1 + 3] = 0
    rt[b0 - 3:] = 0
    lt[: t1 + 3] = 0
    lt[b0 - 3:] = 0
    yt = _ticks(rt, lt, len(yticks))
    if len(xt) != len(xticks) or len(yt) != len(yticks):
        raise RuntimeError(f"ticks found x {xt}, y {yt}; expected {len(xticks)} and {len(yticks)}")
    xpx, xv = list(xt), list(xticks)
    for pos, v in zip(((l0 + l1 - 1) / 2.0, (r0 + r1 - 1) / 2.0), xedges):
        if v is not None:
            xpx.append(pos)
            xv.append(v)
    ypx, yv = list(yt), list(yticks)
    for pos, v in zip(((t0 + t1 - 1) / 2.0, (b0 + b1 - 1) / 2.0), yedges):
        if v is not None:
            ypx.append(pos)
            yv.append(v)
    bx, ax = np.polyfit(xpx, xv, 1)
    by, ay = np.polyfit(ypx, yv, 1)
    mx = float(np.max(np.abs(np.array(xv) - (ax + bx * np.array(xpx))) / abs(bx)))
    my = float(np.max(np.abs(np.array(yv) - (ay + by * np.array(ypx))) / abs(by)))
    return dict(rgb=rgb, ink=ink, H=H, W=W, box=(l1, t1, r0, b0), ax=ax, bx=bx, ay=ay, by=by,
                mis=max(mx, my))


def _val(cal, row, err, col, note):
    y = cal["ay"] + cal["by"] * row
    x_err = (BLOCK / 2 + cal["mis"]) * abs(cal["bx"])
    return {"y": float(y), "lo": float(cal["ay"] + cal["by"] * (row + err)),
            "hi": float(cal["ay"] + cal["by"] * (row - err)), "px": [float(col), float(row)],
            "px_lo": float(row - err), "px_hi": float(row + err),
            "note": note + f"; x read to +/- {x_err:.2g}"}


def curve(cal, at, colour, pick="top"):
    rgb = cal["rgb"]
    mask = COLOURS[colour](rgb[..., 0], rgb[..., 1], rgb[..., 2])
    l1, t1, r0, b0 = cal["box"]
    out = []
    for x in at:
        c = int(round((float(x) - cal["ax"]) / cal["bx"]))
        col = mask[:, max(c - 3, l1 + 1):min(c + 4, r0)].any(axis=1)
        runs = []
        for s, e in _runs(col):
            if runs and s - runs[-1][1] <= 4:
                runs[-1] = (runs[-1][0], e)
            else:
                runs.append((s, e))
        if not runs:
            out.append({"x": float(x), "y": None, "note": f"no {colour} pixels here: hidden"})
            continue
        s, e = runs[0] if pick == "top" else runs[-1]
        row = (s + e - 1) / 2.0
        err = (e - s) / 2.0 + BLOCK / 2 + cal["mis"]
        out.append({"x": float(x), **_val(cal, row, err, c, f"{colour} run rows {s}-{e - 1} at column {c}")})
    return out


def dots(cal):
    ink = cal["ink"].copy()
    l1, t1, r0, b0 = cal["box"]
    inside = np.zeros_like(ink)
    inside[t1 + 1:b0, l1 + 1:r0] = True
    ink &= inside
    edt = ndi.distance_transform_edt(ink)
    lab, n = ndi.label(edt > 0.6 * edt.max())
    err = BLOCK / 2 + cal["mis"]
    out = []
    for i, sl in enumerate(ndi.find_objects(lab), start=1):
        rr, cc = np.nonzero(lab[sl] == i)
        row, col = float(rr.mean() + sl[0].start), float(cc.mean() + sl[1].start)
        x = cal["ax"] + cal["bx"] * col
        out.append({"x": float(x), **_val(cal, row, err, col, f"dot at column {col:.0f}, row {row:.0f}")})
    out.sort(key=lambda d: d["x"])
    return out


def level(cal, at, nth):
    ink = cal["ink"]
    l1, t1, r0, b0 = cal["box"]
    out = []
    for x in at:
        c = int(round((float(x) - cal["ax"]) / cal["bx"]))
        frac = ink[:, max(c - 30, l1 + 4):min(c + 31, r0 - 4)].mean(axis=1)
        frac[: t1 + 4] = 0
        frac[b0 - 4:] = 0
        runs = [(s, e) for s, e in _runs(frac > 0.25) if e - s < 30]
        if len(runs) <= nth:
            out.append({"x": float(x), "y": None, "note": "dashed line not found"})
            continue
        s, e = runs[nth]
        row = (s + e - 1) / 2.0
        err = (e - s) / 2.0 + BLOCK / 2 + cal["mis"]
        out.append({"x": float(x), **_val(cal, row, err, c, f"dashed line rows {s}-{e - 1} around column {c}")})
    return out
