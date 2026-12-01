"""Shared reading code for Fig. 3 C (cosedimentation: % vinculin in pellet against actin
concentration), a raster image embedded in the PDF.

The panel has a dark grey y axis with outward ticks on its left and an x axis with ticks
below it; four point series (black, red, grey, pink filled circles, each with an SEM bar
of its own colour, capped at both ends) and four fitted curves in the same colours.

Calibration: the axis lines are the longest dark neutral runs; the tick marks are the dark
runs just outside them. The printed labels a reading file supplies are matched to the
ticks in order (y from the bottom, x from the left) and a straight line is fitted to
each axis; the worst residual is the misfit.

Colours (from the image): black < 80 grey level; red points R > 200, G < 70; the red curve
is darker (about 170, 30, 30); grey points and curve are neutral grey 120-200; pink
points (255, 130, 130) and pink curve (235, 160, 170) have R high and G 100-210.

Curves are read in the column of each requested x: the run of curve-coloured pixels
there (at least 3 px long; the one nearest the previous reading if several). The value
is the run's centre; the interval is its half length plus one source pixel (5 px) plus
the misfit.

Points: the colour mask is opened with a disk smaller than a marker and larger than a
line, so only markers remain; each connected blob larger than `min_area` is a marker,
and its centroid is the point. Its SEM bar is the stem of the bar colour in the marker's
column (within 4 px), followed away from the marker with gaps of up to `gap` px bridged
(other lines cross it); its end is the cap's centre if a cap shows (a run wider than
2.5 stems), else the last stem row. A bar that does not leave the marker is reported as
at most the marker's edge.
"""

import numpy as np
from scipy import ndimage

SRC = 5.0  # one source pixel of the embedded image, in rendered px


def rgb(img):
    return np.asarray(img, dtype=float)[..., :3]


def masks(img):
    a = rgb(img)
    R, G, B = a[..., 0], a[..., 1], a[..., 2]
    v = a.mean(axis=2)
    spread = a.max(axis=2) - a.min(axis=2)
    return {
        "dark": (v < 170) & (spread < 30),  # axis lines are 40-160 grey in the JPEG
        "black": (v < 80) & (spread < 40),
        "red_point": (R > 200) & (G < 95) & (B < 100),  # a pale bar crossing a marker lifts G to ~85
        "red_curve": (R > 120) & (G < 90) & (B < 90) & (R - G > 70),
        "red_bar": (R > 120) & (G < 175) & (R - G > 45),  # the red SEM bars are pale (about 205, 146, 145)
        "gray": (spread < 22) & (v > 115) & (v < 205),
        "gray_bar": (spread < 22) & (v > 115) & (v < 228),
        "pink": (R > 210) & (G > 100) & (G < 212) & (R - G > 35),
        "pink_bar": (R > 210) & (G > 165) & (R - G > 15) & (R - G < 48),  # about 227, 198, 197
        "dark_bar": (v < 170) & (spread < 30),  # the black series' SEM bars are dark grey, not black
    }


def _runs(v):
    v = np.asarray(v, dtype=bool)
    if not v.any():
        return []
    d = np.diff(np.concatenate([[0], v.astype(int), [0]]))
    return list(zip(np.where(d == 1)[0], np.where(d == -1)[0]))


def _centres(v):
    return [(s + e - 1) / 2 for s, e in _runs(v)]


def calibrate(img, y_labels, x_labels):
    dark = masks(img)["dark"]
    H, W = dark.shape
    # y axis: the column with the longest dark run in the left third
    best = (0, 0)
    for c in range(W // 3):
        for s, e in _runs(dark[:, c]):
            if e - s > best[0]:
                best = (e - s, c, s, e)
    _, yc, ys, ye = best
    # x axis: the row with the longest dark run in the lower part
    bx = (0, 0)
    for r in range(H // 2, H):
        for s, e in _runs(dark[r]):
            if e - s > bx[0]:
                bx = (e - s, r, s, e)
    _, xr, xs, xe = bx
    ycols = [c for c in range(yc - 10, yc + 11) if dark[ys + 20:ye - 20, c].mean() > 0.9]
    xrows = [r for r in range(xr - 10, xr + 11) if dark[r, xs + 20:xe - 20].mean() > 0.9]
    y0, x1 = min(ycols), max(xrows)
    a = rgb(img)
    tick = (a.mean(axis=2) < 175) & (a.max(axis=2) - a.min(axis=2) < 30)  # ticks are lighter in places
    left = tick[:, y0 - 14:y0 - 4].mean(axis=1) > 0.4
    left[:ys - 10] = False
    left[x1 + 10:] = False
    ty = sorted(_centres(left), reverse=True)
    below = tick[x1 + 3:x1 + 12, :].mean(axis=0) > 0.4
    below[:y0 - 3] = False
    below[xe + 10:] = False
    tx = sorted(_centres(below))
    fits = {}
    for name, ticks, labels in (("y", ty, y_labels), ("x", tx, x_labels)):
        vals = np.array([float(v) for v in labels])
        if len(ticks) < len(vals):
            raise ValueError(f"{name}: found {len(ticks)} ticks for {len(vals)} labels")
        px = np.array(ticks[:len(vals)])
        a, b = np.polyfit(px, vals, 1)
        fits[name] = (a, b, float(np.max(np.abs(a * px + b - vals))))
    return fits, (min(ycols), max(ycols)), (min(xrows), max(xrows))


def read_curve(img, at, color, y_labels, x_labels):
    fits, ycols, xrows = calibrate(img, y_labels, x_labels)
    ay, by, my = fits["y"]
    ax, bx, mx = fits["x"]
    ms = masks(img)
    m = ms[color].copy()
    if color in ("gray", "pink"):  # the anti-aliased edges of the black and red lines look grey / pink
        near = ndimage.binary_dilation(ms["black"] | ms["red_curve"], iterations=8)
        m &= ~near
    m[:, :ycols[1] + 3] = False
    m[xrows[0] - 2:, :] = False
    out, prev = [], None
    for x in at:
        c = int(round((x - bx) / ax))
        runs = [(s, e) for s, e in _runs(m[:, c]) if e - s >= 3]
        if not runs:
            out.append({"x": x, "y": None, "note": "no curve pixels in this column"})
            continue
        if prev is None:
            s, e = max(runs, key=lambda t: t[1] - t[0])
        else:
            s, e = min(runs, key=lambda t: abs((t[0] + t[1]) / 2 - prev))
        row = (s + e - 1) / 2
        prev = row
        half = (e - s) / 2 + SRC + my / abs(ay)
        y = ay * row + by
        lo, hi = sorted((ay * (row + half) + by, ay * (row - half) + by))
        out.append({"x": x, "y": float(y), "lo": float(lo), "hi": float(hi), "px": [c, float(row)],
                    "px_lo": float(row - half), "px_hi": float(row + half),
                    "note": f"run of {e - s} px{'; several runs, nearest the previous taken' if len(runs) > 1 else ''}"})
    return out


def _disk(r):
    y, x = np.ogrid[-r:r + 1, -r:r + 1]
    return x * x + y * y <= r * r


def _stem_end(bar, c, start, step, gap, H):
    """Follow the bar stem in columns c-4..c+4 from `start` in direction `step`."""
    cols = slice(int(c) - 4, int(c) + 5)
    r, last, miss = start, None, 0
    while 0 <= r < H:
        if bar[r, cols].any():
            last, miss = r, 0
        else:
            miss += 1
            if miss > gap:
                break
        r += step
    if last is None:
        return None, None
    stem = []
    for rr in range(last, last - step * 40, -step):
        if not 0 <= rr < H:
            break
        w = 0
        for s, e in _runs(bar[rr, int(c) - 60:int(c) + 61]):
            if s <= 60 <= e:
                w = e - s
        stem.append((rr, w))
    widths = [w for _, w in stem if w > 0]
    sw = float(np.median(widths[len(widths) // 2:])) if widths else 6.0
    cap = [rr for rr, w in stem[:25] if w > 2.5 * max(sw, 4)]
    if cap:
        return (min(cap) + max(cap)) / 2, True
    return float(last), False


def read_points(img, color, bar_color, y_labels, x_labels, radius=12, min_area=900, gap=24):
    fits, ycols, xrows = calibrate(img, y_labels, x_labels)
    ay, by, my = fits["y"]
    ax, bx, mx = fits["x"]
    ms = masks(img)
    m = ms[color]
    bar = ms[bar_color]
    H, W = m.shape
    opened = ndimage.binary_opening(m, structure=_disk(radius))
    lab, n = ndimage.label(opened)
    out = []
    for i in range(1, n + 1):
        blob = lab == i
        area = int(blob.sum())
        if area < min_area:
            continue
        rows, cols = np.nonzero(blob)
        r, c = rows.mean(), cols.mean()
        rtop, rbot = rows.min(), rows.max()
        diam = rbot - rtop + 1
        note = [f"marker {area} px, {diam} px tall"]
        x = ax * c + bx
        y = ay * r + by
        half = SRC + my / abs(ay)
        rec = {"x": float(x), "y": float(y), "px": [float(c), float(r)]}
        lo, hi = sorted((ay * (r + half) + by, ay * (r - half) + by))
        rec.update(lo=float(lo), hi=float(hi))
        ends = {}
        for step, key in ((-1, "up"), (1, "down")):
            start = int(rtop - 3) if step < 0 else int(rbot + 3)
            e, capped = _stem_end(bar, c, start, step, gap, H)
            if e is None or abs(e - start) < 4:
                ends[key] = None
            else:
                ends[key] = (e, capped)
        if ends["up"] is None and ends["down"] is None:
            ends["up"] = (float(rtop), False)
            ends["down"] = (float(rbot), False)
            note.append("error bar hidden inside the marker: at most the marker")
        elif ends["up"] is None:
            ends["up"] = (2 * r - ends["down"][0], False)
            note.append("upper bar end hidden: taken as the mirror of the lower")
        elif ends["down"] is None:
            ends["down"] = (2 * r - ends["up"][0], False)
            note.append("lower bar end hidden: taken as the mirror of the upper")
        for key in ("up", "down"):
            if ends[key][1]:
                note.append(f"{key} end at cap")
        hi_row, lo_row = ends["up"][0], ends["down"][0]
        eh = SRC + my / abs(ay)
        rec["bar_hi"] = float(ay * hi_row + by)
        rec["bar_lo"] = float(ay * lo_row + by)
        rec["bar_hi_outer"] = float(ay * (hi_row - eh) + by)
        rec["bar_lo_outer"] = float(ay * (lo_row + eh) + by)
        rec["px_lo"] = float(hi_row)
        rec["px_hi"] = float(lo_row)
        rec["note"] = "; ".join(note) + f"; misfit y {my:.3g}, x {mx:.3g}"
        out.append(rec)
    return sorted(out, key=lambda t: t["x"])
