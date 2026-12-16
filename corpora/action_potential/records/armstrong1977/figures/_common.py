"""Shared helpers for the figure readings of armstrong1977 (all figures are clean line drawings).

Everything is found in the rendered crop itself:
- axis lines: the longest straight dark runs (vertical for an ordinate, horizontal for an abscissa);
- ticks: short dark strokes leaving an axis line on one side, grouped by position;
- markers: the dark mask with its enclosed holes filled, opened with a disc smaller than a marker, so
  that thin lines, curves and text strokes vanish and each marker (open or filled) becomes one blob.
  An open marker has a light interior, a filled one a dark interior. A blob's shape gives its kind:
  area / bounding-box area is about 1 for a square, pi/4 for a circle and 1/2 for a triangle.
An axis is fitted by least squares to (tick pixel, printed label) pairs; its misfit (largest tick
residual, px) goes into every interval.
"""
import numpy as np
from scipy import ndimage as ndi


def dark_mask(image, thr=128):
    g = image.astype(float)
    if g.ndim == 3:
        g = g[..., :3].mean(axis=2)
    return g < thr


def groups(idx, gap=1):
    out = []
    for c in idx:
        if out and c - out[-1][-1] <= gap:
            out[-1].append(c)
        else:
            out.append([c])
    return out


def longest_run(v):
    best, start, cur, s = 0, 0, 0, 0
    for i, x in enumerate(v):
        if x:
            if cur == 0:
                s = i
            cur += 1
            if cur > best:
                best, start = cur, s
        else:
            cur = 0
    return best, start


def vertical_axis(dark, c_lo, c_hi):
    """Column band of the longest vertical dark run between c_lo and c_hi: (centre col, row0, row1)."""
    best = (0, 0, 0)
    for c in range(c_lo, c_hi):
        n, s = longest_run(dark[:, c])
        if n > best[0]:
            best = (n, c, s)
    n, c, s = best
    cols = [cc for cc in range(max(0, c - 30), min(dark.shape[1], c + 31))
            if longest_run(dark[s:s + n, cc])[0] > 0.8 * n]
    return float(np.mean(cols)), s, s + n, min(cols), max(cols)


def horizontal_axis(dark, r_lo, r_hi):
    best = (0, 0, 0)
    for r in range(r_lo, r_hi):
        n, s = longest_run(dark[r, :])
        if n > best[0]:
            best = (n, r, s)
    n, r, s = best
    rows = [rr for rr in range(max(0, r - 30), min(dark.shape[0], r + 31))
            if longest_run(dark[rr, s:s + n])[0] > 0.8 * n]
    return float(np.mean(rows)), s, s + n, min(rows), max(rows)


def ticks_vertical_axis(dark, c_left, c_right, r0, r1, side, lo=10, hi=60, min_rows=3):
    """Rows of ticks leaving a vertical axis (occupying columns c_left..c_right) to `side`
    ('left' or 'right'): rows where the pixels from lo to hi px beyond the axis edge are all dark
    for at least `lo` px. Returns the middle row of each group."""
    rows = []
    for r in range(r0, r1):
        if side == "right":
            seg = dark[r, c_right + 2:c_right + 2 + hi]
        else:
            seg = dark[r, max(0, c_left - 1 - hi):c_left - 1][::-1]
        n = 0
        for v in seg:
            if not v:
                break
            n += 1
        if n >= lo:
            rows.append(r)
    return [float(np.mean(g)) for g in groups(rows) if len(g) >= min_rows]


def ticks_horizontal_axis(dark, r_top, r_bot, c0, c1, side, lo=10, hi=60, min_cols=3):
    cols = []
    for c in range(c0, c1):
        if side == "up":
            seg = dark[max(0, r_top - 1 - hi):r_top - 1, c][::-1]
        else:
            seg = dark[r_bot + 2:r_bot + 2 + hi, c]
        n = 0
        for v in seg:
            if not v:
                break
            n += 1
        if n >= lo:
            cols.append(c)
    return [float(np.mean(g)) for g in groups(cols) if len(g) >= min_cols]


def merge_close(ts, gap=40):
    """Tick candidates closer than `gap` px are pieces of one broken tick: replace by their mean."""
    out = []
    for t in sorted(ts):
        if out and t - out[-1][-1] < gap:
            out[-1].append(t)
        else:
            out.append([t])
    return [float(np.mean(g)) for g in out]


def fit_axis(px, labels, log=False):
    """Least-squares value = a*px + b (or log10 value). Returns (a, b, misfit_px, residuals_px)."""
    px = np.asarray(px, float)
    v = np.log10(np.asarray(labels, float)) if log else np.asarray(labels, float)
    a, b = np.polyfit(px, v, 1)
    res = (np.polyval([a, b], px) - v) / a
    return float(a), float(b), float(np.max(np.abs(res))), [float(x) for x in res]


def blobs(dark, radius, box=None):
    """Marker blobs: holes filled, opened with a disc of `radius`. Each: dict with centre (c, r),
    bbox, area, fill (area/bbox area), interior darkness (fraction of the original dark mask
    inside the blob eroded by radius/2)."""
    filled = ndi.binary_fill_holes(dark)
    y, x = np.ogrid[-radius:radius + 1, -radius:radius + 1]
    disc = x * x + y * y <= radius * radius
    op = ndi.binary_opening(filled, structure=disc)
    lab, n = ndi.label(op)
    out = []
    for i, sl in enumerate(ndi.find_objects(lab), start=1):
        m = lab[sl] == i
        rr, cc = np.nonzero(m)
        r = rr.mean() + sl[0].start
        c = cc.mean() + sl[1].start
        if box is not None and not (box[0] <= c <= box[2] and box[1] <= r <= box[3]):
            continue
        h, w = m.shape
        er = ndi.binary_erosion(m, iterations=max(1, radius // 2))
        inner = dark[sl][er]
        out.append({"c": float(c), "r": float(r), "w": w, "h": h, "area": int(m.sum()),
                    "fill": float(m.sum()) / (w * h), "dark_in": float(inner.mean()) if inner.size else 1.0,
                    "bbox": (sl[1].start, sl[0].start, sl[1].stop - 1, sl[0].stop - 1)})
    return out


def holes(dark, box, amin=200, amax=6000, max_side=90):
    """Light regions fully enclosed by dark: the interiors of open markers (and of letters).
    Pieces of one interior split by a crossing line are merged when their union stays within the
    size of one interior (`max_side` px). Returns dicts with centre, bbox, area and fill
    (area / bbox area) of the merged interior."""
    hole = ndi.binary_fill_holes(dark) & ~dark
    lab, n = ndi.label(hole)
    pieces = []
    for i, sl in enumerate(ndi.find_objects(lab), start=1):
        m = lab[sl] == i
        a = int(m.sum())
        if a < 15:
            continue
        r0, r1, c0, c1 = sl[0].start, sl[0].stop - 1, sl[1].start, sl[1].stop - 1
        cc, rr = (c0 + c1) / 2, (r0 + r1) / 2
        if not (box[0] <= cc <= box[2] and box[1] <= rr <= box[3]):
            continue
        pieces.append([c0, r0, c1, r1, a])
    pieces.sort(key=lambda p: -p[4])
    merged = []
    for p in pieces:
        for m in merged:
            u = [min(m[0], p[0]), min(m[1], p[1]), max(m[2], p[2]), max(m[3], p[3])]
            gapc = max(p[0] - m[2], m[0] - p[2])
            gapr = max(p[1] - m[3], m[1] - p[3])
            if u[2] - u[0] <= max_side and u[3] - u[1] <= max_side and gapc <= 14 and gapr <= 14:
                m[:4] = u
                m[4] += p[4]
                break
        else:
            merged.append(list(p))
    out = []
    for c0, r0, c1, r1, a in merged:
        w, h = c1 - c0 + 1, r1 - r0 + 1
        if not (amin <= a <= amax):
            continue
        out.append({"c": (c0 + c1) / 2.0, "r": (r0 + r1) / 2.0, "w": w, "h": h, "area": a,
                    "fill": a / float(w * h), "bbox": (c0, r0, c1, r1)})
    return out


def filled_markers(dark, radius, box, amin, amax):
    """Solid dots: what survives an opening of the dark mask with a disc of `radius` (lines, rings
    and text strokes are thinner than the disc)."""
    y, x = np.ogrid[-radius:radius + 1, -radius:radius + 1]
    disc = x * x + y * y <= radius * radius
    op = ndi.binary_opening(dark, structure=disc)
    lab, n = ndi.label(op)
    out = []
    for i, sl in enumerate(ndi.find_objects(lab), start=1):
        m = lab[sl] == i
        a = int(m.sum())
        rr, cc = np.nonzero(m)
        r, c = rr.mean() + sl[0].start, cc.mean() + sl[1].start
        if not (box[0] <= c <= box[2] and box[1] <= r <= box[3]) or not (amin <= a <= amax):
            continue
        out.append({"c": float(c), "r": float(r), "w": m.shape[1], "h": m.shape[0], "area": a,
                    "bbox": (sl[1].start, sl[0].start, sl[1].stop - 1, sl[0].stop - 1)})
    return out


def marker_size(dark, box):
    """Interior half-size and stroke width of the open markers, measured on the clean ones: the
    median half-width of enclosed light regions 25-70 px across, and the median dark run from each
    such interior's centre row outwards to the left."""
    hs = [h for h in holes(dark, box) if 25 <= h["w"] <= 70 and 25 <= h["h"] <= 70 and abs(h["w"] - h["h"]) <= 6]
    half = float(np.median([(h["w"] + h["h"]) / 4.0 for h in hs]))
    strokes = []
    for h in hs:
        r, c = int(round(h["r"])), int(h["bbox"][0]) - 1
        n = 0
        while c - n >= 0 and dark[r, c - n]:
            n += 1
        if 2 <= n <= 20:
            strokes.append(n)
    return half, float(np.median(strokes))


TRI = {"hw": None, "hh": None}


def triangle_size(dark, box):
    """Half-width and half-height of the interiors of the open triangles (enclosed light regions
    filling 50-66% of their bounding box, 25-70 px across): medians."""
    hs = [h for h in holes(dark, box) if 0.5 <= h["fill"] <= 0.66 and 25 <= h["w"] <= 70 and 25 <= h["h"] <= 70]
    return float(np.median([h["w"] for h in hs])) / 2.0, float(np.median([h["h"] for h in hs])) / 2.0


def _templates(kind, half, stroke):
    R = int(np.ceil(half + stroke + 6))
    y, x = np.mgrid[-R:R + 1, -R:R + 1].astype(float)
    if kind == "circle":
        d = np.hypot(x, y)
    elif kind == "square":
        d = np.maximum(np.abs(x), np.abs(y))
    else:  # triangle pointing up, centred on its bounding box; interior half-width hw, half-height hh
        hw, hh = TRI["hw"] or half, TRI["hh"] or half
        L = np.hypot(hw, 2 * hh)
        # signed distances to the three sides of the interior (positive outside)
        d_base = y - hh
        d_left = (-2 * hh * (x + hw) - hw * (y - hh)) / L
        d_right = (2 * hh * (x - hw) - hw * (y - hh)) / L
        sd = np.maximum.reduce([d_base, d_left, d_right])
        ring = (sd >= 1) & (sd <= stroke - 1)
        inner = sd <= -4
        return ring.astype(float) / ring.sum(), inner.astype(float) / inner.sum()
    ring = (d >= half + 1) & (d <= half + stroke - 1)
    inner = d <= max(half - 4, 0.5 * half)
    return ring.astype(float) / ring.sum(), inner.astype(float) / inner.sum()


def score_map(dark, kind, half, stroke):
    from scipy.signal import fftconvolve
    ring, inner = _templates(kind, half, stroke)
    f = dark.astype(float)
    return fftconvolve(f, ring[::-1, ::-1], mode="same") - fftconvolve(f, inner[::-1, ::-1], mode="same")


def template_markers(dark, box, kind, half, stroke, thr=0.55, others=("circle", "square"), margin=0.1):
    """Open markers of `kind` by template matching: a ring (or square or triangle outline) of the
    measured interior half-size and stroke must be dark while its interior is light. Peaks of the
    score above `thr`, at least one marker half-size apart, inside `box`, and scoring at least
    `margin` better than the other kinds' templates at the same place."""
    s = score_map(dark, kind, half, stroke)
    alt = [score_map(dark, k, half, stroke) for k in others if k != kind]
    mx = ndi.maximum_filter(s, size=int(half * 1.5))
    pk = np.argwhere((s == mx) & (s > thr))
    out = []
    for r, c in pk:
        if not (box[0] <= c <= box[2] and box[1] <= r <= box[3]):
            continue
        if any(a[r, c] > s[r, c] - margin for a in alt):
            continue
        # sub-pixel centre: score-weighted mean over the 5 x 5 neighbourhood
        sl = s[r - 2:r + 3, c - 2:c + 3]
        w = np.clip(sl - sl.min(), 0, None)
        yy, xx = np.mgrid[-2:3, -2:3]
        rr = r + (w * yy).sum() / w.sum() if w.sum() > 0 else r
        cc = c + (w * xx).sum() / w.sum() if w.sum() > 0 else c
        out.append({"c": float(cc), "r": float(rr), "score": float(s[r, c])})
    # merge peaks closer than one half-size (plateaus)
    out.sort(key=lambda m: -m["score"])
    keep = []
    for m in out:
        if all(np.hypot(m["c"] - k["c"], m["r"] - k["r"]) > half for k in keep):
            keep.append(m)
    return keep


def occluded_markers(dark, box, kind, half, stroke, found, occluders, thr=0.7, visible="lower"):
    """Open markers of `kind` drawn partly under another marker (white-filled, so only one half
    shows): peaks of a half-ring template (`visible` half) above `thr`, whose centre is not already a
    found marker and lies 0.8-2.2 half-sizes beyond an occluding marker (a dict list `occluders`):
    below it when the lower half shows, above it when the upper half shows."""
    from scipy.signal import fftconvolve
    R = int(np.ceil(half + stroke + 4))
    y, x = np.mgrid[-R:R + 1, -R:R + 1].astype(float)
    d = np.hypot(x, y) if kind == "circle" else np.maximum(np.abs(x), np.abs(y))
    sgn = 1.0 if visible == "lower" else -1.0
    low = sgn * y >= 0.35 * half
    ring = ((d >= half + 1) & (d <= half + stroke - 1) & low).astype(float)
    inner = ((d <= max(half - 4, 0.5 * half)) & low).astype(float)
    f = dark.astype(float)
    s = (fftconvolve(f, (ring / ring.sum())[::-1, ::-1], mode="same")
         - fftconvolve(f, (inner / inner.sum())[::-1, ::-1], mode="same"))
    mx = ndi.maximum_filter(s, size=int(half * 1.5))
    out = []
    for r, c in np.argwhere((s == mx) & (s > thr)):
        if not (box[0] <= c <= box[2] and box[1] <= r <= box[3]):
            continue
        if any(np.hypot(c - m["c"], r - m["r"]) < half for m in found + out):
            continue
        if not any(abs(c - o["c"]) < 1.2 * half and 0.8 * half < sgn * (r - o["r"]) < 2.2 * half for o in occluders):
            continue
        out.append({"c": float(c), "r": float(r), "score": float(s[r, c]), "occluded": True})
    return out


def bold_mask(dark, stroke):
    """Pixels of strokes much thicker than a marker's: lettering (distance to paper > 1.6 strokes)."""
    return ndi.distance_transform_edt(dark) > 1.6 * stroke


def is_text(dark, m, half, stroke, bold=None):
    """A found 'marker' that is a letter (bold pixels on its own outline) or a legend key (bold
    lettering 1.4-5 half-sizes to its right, in its rows)."""
    if bold is None:
        bold = bold_mask(dark, stroke)
    r, c = int(round(m["r"])), int(round(m["c"]))
    R = int(half + stroke + 6)
    own = bold[max(0, r - R):r + R + 1, max(0, c - R):c + R + 1].sum()
    if own > 40:
        return True
    right = bold[max(0, r - int(half)):r + int(half) + 1, c + int(1.4 * half):c + int(5 * half)].sum()
    return right > 40


def letter_interior(m, hs, half):
    """Is the found 'marker' a letter such as Q: an enclosed interior centred within 0.6 half-sizes of
    it, at least 1.3 half-sizes across, and taller or wider than 4:3 (a marker's interior is as wide
    as it is tall)?"""
    for h in hs:
        if np.hypot(h["c"] - m["c"], h["r"] - m["r"]) <= 0.6 * half:
            if min(h["w"], h["h"]) >= 1.3 * half and not (0.75 <= h["w"] / float(h["h"]) <= 1.34):
                return True
    return False


def legend_key(dark, m, half, found, lab=None):
    """A legend key: a compact dark component (a letter: height at least 1.6 half-sizes, wholly inside
    [c + 1.2, c + 10] x [r - 2.5, r + 2.5] half-sizes, containing no found marker) begins 1.4-5
    half-sizes to the right of the marker, in its rows."""
    if lab is None:
        lab, _ = ndi.label(dark)
    r, c = int(round(m["r"])), int(round(m["c"]))
    win = lab[max(0, r - int(half)):r + int(half) + 1, c + int(1.4 * half):c + int(5 * half)]
    for i in sorted(set(np.unique(win)) - {0}):
        rr, cc = np.nonzero(lab == i)
        if rr.size < 30:
            continue
        if not (cc.min() >= c + 1.2 * half and cc.max() <= c + 10 * half and
                rr.min() >= r - 2.5 * half and rr.max() <= r + 2.5 * half):
            continue
        if rr.max() - rr.min() < 1.6 * half:  # dashes of a dashed curve are lower than a letter
            continue
        if any(cc.min() <= f["c"] <= cc.max() and rr.min() <= f["r"] <= rr.max() for f in found):
            continue
        return True
    return False


def split_wide(ms, dark=None):
    """Filled markers that touch side by side come out of the opening as one wide blob: split a blob
    k = round(width / median width) times along x (equal slices of its pixels' columns)."""
    if not ms:
        return ms
    wmed = float(np.median([m["w"] for m in ms]))
    out = []
    for m in ms:
        k = int(round(m["w"] / wmed))
        if k <= 1:
            out.append(m)
            continue
        c0, r0, c1, r1 = m["bbox"]
        step = (c1 - c0 + 1) / float(k)
        for j in range(k):
            out.append({"c": c0 + (j + 0.5) * step, "r": m["r"], "w": int(step), "h": m["h"], "area": m["area"] // k,
                        "bbox": (int(c0 + j * step), r0, int(c0 + (j + 1) * step), r1), "split": True})
    return out


def hole_kind(h):
    f = h["fill"]
    if f > 0.87:
        return "square"
    if f > 0.64:
        return "circle"
    return "triangle"


def kind(b):
    """'filled', 'square', 'circle' or 'triangle' from a blob's interior darkness and shape."""
    if b["dark_in"] > 0.6:
        return "filled"
    f = b["fill"]
    if f > 0.88:
        return "square"
    if f > 0.66:
        return "circle"
    return "triangle"


def hole_kind_t(h, square_min):
    f = h["fill"]
    if f >= square_min:
        return "square"
    if f > 0.64:
        return "circle"
    return "triangle"


def load(name):
    """Load a sibling helper module by file name (the build loads reading files by path)."""
    import importlib.util
    import os
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), name)
    s = importlib.util.spec_from_file_location(name[:-3], p)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


def to_points(cal, marks, what, centre_px=3.0):
    """Readings for marker centres. cal: fx(c) -> x, fy(r) -> y (y may be log10-calibrated, then
    fy gives the value), misfit_y (px). The 95% interval is the centring error plus the y misfit,
    in px, mapped through fy."""
    out = []
    for m in sorted(marks, key=lambda m: m["c"]):
        c, r = m["c"], m["r"]
        dpx = centre_px + cal["misfit_y"]
        y = cal["fy"](r)
        a, b = cal["fy"](r + dpx), cal["fy"](r - dpx)
        out.append(point(cal["fx"](c), y, a, b, c, r, r + dpx, r - dpx,
                         "%s; interval: %.0f px centring + %.1f px y-axis misfit" % (what, centre_px, cal["misfit_y"])))
    return out


def point(x, y, lo, hi, c, r, r_lo, r_hi, note):
    return {"x": float(x), "y": float(y), "lo": float(min(lo, hi)), "hi": float(max(lo, hi)),
            "px": [float(c), float(r)], "px_lo": float(r_lo), "px_hi": float(r_hi), "note": note}
