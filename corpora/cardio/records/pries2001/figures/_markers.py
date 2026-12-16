"""Shared reading code for Figs. 6 and 7 of pries2001 (PDF p. 8): marker plots of functional network
parameters against a sensitivity parameter (kp, kc or km, % of the optimized value).

The panels are a binary scan (one scan pixel is a 3 x 3 block at 900 dpi). Everything is taken from
the image:

* Calibration. The plot box is found from its frame lines (the longest dark rows and columns). Tick
  marks are the short dark runs just outside the frame: below the bottom line (x), left of the left
  line (left y axis) and right of the right line (right y axis). The ticks alternate labelled and
  unlabelled; each axis is matched to its printed labels (passed in by the caller, the only numbers
  typed in) by taking the ticks in order at the printed step, and a straight line is fitted through
  (pixel, value). The misfit (rms, px) is reported in every note.
* Open markers (circles, triangles) are drawn white-filled, so each has a white interior enclosed by
  ink: an enclosed white region (a "hole") of marker size. Its shape gives the marker type: the
  interior of a circle fills ~0.79 of its bounding box and is as wide as high; that of a triangle
  fills ~0.5-0.65 and is widest at the bottom. Letter holes in the labels ("e", "a", "O") are
  dropped by size (outside 0.75-1.35 x the median size of holes of that shape) or by shape. The marker's centre is the
  centre of the hole for a circle; for a triangle it is the middle of the outer ink extent along the
  hole's central column (apex to base), and the interval is widened by a sixth of the triangle's
  height, since a triangle's plotted point may be its centroid rather than the middle of its height.
  Where a line runs through that column (the dashed line at 100 %), the ink run is too long; the
  centre is then the interior's middle plus the median offset of the regular triangles.
* Filled squares are what survives a morphological opening of the ink with a square of 0.6 of the
  square marker's side (found as the median side of the surviving blobs after a first opening by
  the line thickness x 2): lines, outlines and letters are thinner and vanish.
* Each requested x is matched to the marker of the requested type whose centre column is within
  0.4 of the marker spacing; the value read is the marker's centre. Where markers of two series
  overlap so that the interior is broken, the marker is found by matching its own template (built
  from its clean instances in the same image: pixels dark in 80% of them form the outline, pixels
  white in 80% and enclosed form the interior) in that column; the score is the dark fraction of
  the outline minus half the dark fraction of the interior, accepted from 0.65 (a filled region
  scores 0.5), and the interval is widened by one scan pixel. Below that, the value is None.

95% interval on y: +-(1.5 scan pixels + 2 x calibration misfit) around the centre, widened for
triangles as above. The x of each marker is checked against the requested x (note if off by more
than 0.5 of the axis unit).
"""
from __future__ import annotations

import numpy as np
from scipy import ndimage as ndi


def _frame(dark):
    H, W = dark.shape
    rows = dark.sum(axis=1)
    cols = dark.sum(axis=0)
    long_r = np.where(rows > 0.5 * W)[0]
    long_c = np.where(cols > 0.5 * H)[0]

    def groups(idx):
        out, cur = [], [idx[0]]
        for i in idx[1:]:
            if i == cur[-1] + 1:
                cur.append(i)
            else:
                out.append(cur)
                cur = [i]
        out.append(cur)
        return [(g[0], g[-1]) for g in out]

    gr, gc = groups(long_r), groups(long_c)
    top, bottom = gr[0], gr[-1]
    left, right = gc[0], gc[-1]
    return top, bottom, left, right


def _runs(v):
    out, start = [], None
    for i, b in enumerate(list(v) + [False]):
        if b and start is None:
            start = i
        elif not b and start is not None:
            out.append((start, i - 1))
            start = None
    return out


def _ticks(profile_mask, lengths_mask):
    """Tick centres along an axis: runs of positions where the band next to the frame is dark."""
    runs = _runs(profile_mask)
    out = []
    for a, b in runs:
        if b - a + 1 > 30:  # too wide for a tick (a label or a frame line along the band)
            continue
        out.append(((a + b + 1) / 2.0, int(lengths_mask[a:b + 1].max())))
    return out


def _fit(px, vals):
    px, vals = np.asarray(px, float), np.asarray(vals, float)
    a, b = np.polyfit(px, vals, 1)
    resid_px = (vals - (a * px + b)) / a
    return a, b, float(np.sqrt(np.mean(resid_px ** 2)))


def calibrate(image, x_labels, yl_labels, yr_labels=None, band=6):
    """Fit the x axis, the left y axis and (optionally) the right y axis.

    *_labels: (first printed value, step between ticks, number of ticks)."""
    gray = image.astype(float).mean(axis=2)
    dark = gray < 128
    (t0, t1), (b0, b1), (l0, l1), (r0, r1) = _frame(dark)
    # x ticks: below the bottom frame line, within the frame's columns (+ a margin for the corners)
    strip = dark[b1 + 1 + band:b1 + 1 + band + 6, :]
    prof = strip.all(axis=0)
    lens = np.zeros(dark.shape[1], int)
    for c in range(dark.shape[1]):
        k = 0
        while b1 + 1 + k < dark.shape[0] and dark[b1 + 1 + k, c]:
            k += 1
        lens[c] = k
    xt = [t for t in _ticks(prof, lens) if l0 - 15 <= t[0] <= r1 + 15]
    # left y ticks
    strip = dark[:, l0 - band - 6:l0 - band]
    prof = strip.all(axis=1)
    lens_l = np.zeros(dark.shape[0], int)
    for r in range(dark.shape[0]):
        k = 0
        while l0 - 1 - k >= 0 and dark[r, l0 - 1 - k]:
            k += 1
        lens_l[r] = k
    ylt = [t for t in _ticks(prof, lens_l) if t0 - 15 <= t[0] <= b1 + 15]
    out = {"frame": (t0, t1, b0, b1, l0, l1, r0, r1)}

    def assign(ticks, labels, name, reverse=False):
        first, step, n = labels
        pos = sorted(t[0] for t in ticks)
        if reverse:
            pos = pos[::-1]
        if len(pos) != n:
            raise ValueError(f"{name}: found {len(pos)} ticks, expected {n}: {pos}")
        vals = [first + step * i for i in range(n)]
        a, b, mis = _fit(pos, vals)
        out[name] = (a, b, mis, pos)

    assign(xt, x_labels, "x")
    assign(ylt, yl_labels, "yl", reverse=True)
    if yr_labels is not None:
        strip = dark[:, r1 + 1 + band:r1 + 1 + band + 6]
        prof = strip.all(axis=1)
        lens_r = np.zeros(dark.shape[0], int)
        for r in range(dark.shape[0]):
            k = 0
            while r1 + 1 + k < dark.shape[1] and dark[r, r1 + 1 + k]:
                k += 1
            lens_r[r] = k
        yrt = [t for t in _ticks(prof, lens_r) if t0 - 15 <= t[0] <= b1 + 15]
        assign(yrt, yr_labels, "yr", reverse=True)
    return out, dark


def _holes(dark, frame):
    t0, t1, b0, b1, l0, l1, r0, r1 = frame
    inside = np.zeros_like(dark)
    inside[t1 + 1:b0, l1 + 1:r0] = True
    white = (~dark) & inside
    lab, n = ndi.label(white)
    objs = ndi.find_objects(lab)
    holes = []
    for i, sl in enumerate(objs, start=1):
        if sl is None:
            continue
        h = sl[0].stop - sl[0].start
        w = sl[1].stop - sl[1].start
        if h > 120 or w > 120:  # the background, or regions between curves
            continue
        m = lab[sl] == i
        area = int(m.sum())
        if area < 40:
            continue
        # enclosed: does not touch the plot frame
        if sl[0].start <= t1 + 1 or sl[0].stop >= b0 or sl[1].start <= l1 + 1 or sl[1].stop >= r0:
            continue
        fill = area / float(h * w)
        # where is the hole widest: bottom third vs top third
        widths = m.sum(axis=1)
        k = max(1, h // 3)
        bottom_heavy = widths[-k:].mean() / max(widths[:k].mean(), 1e-9)
        cy, cx = ndi.center_of_mass(m)
        holes.append({"row": sl[0].start + cy + 0.5, "col": sl[1].start + cx + 0.5, "area": area,
                      "h": h, "w": w, "fill": fill, "bottom_heavy": bottom_heavy,
                      "r0": sl[0].start, "r1": sl[0].stop, "c0": sl[1].start, "c1": sl[1].stop})
    return holes


def _classify(hole):
    aspect = hole["w"] / hole["h"]
    if hole["fill"] > 0.68 and 0.8 < aspect < 1.25 and hole["bottom_heavy"] < 1.6:
        return "circle"
    if 0.35 < hole["fill"] < 0.70 and hole["bottom_heavy"] > 2.3:
        return "triangle"
    return None


def open_markers(dark, frame, kind):
    hs = [h for h in _holes(dark, frame) if _classify(h) == kind]
    if not hs:
        return []
    med = float(np.median([h["area"] for h in hs]))
    hs = [h for h in hs if 0.75 * med <= h["area"] <= 1.35 * med]
    out = []
    for h in hs:
        if kind == "circle":
            out.append({"col": h["col"], "row": h["row"], "extra": 0.0, "size": h["area"]})
        else:
            c = int(round((h["c0"] + h["c1"]) / 2.0))
            # outer apex: go up from the hole top through the ink; outer base: down from the hole bottom
            r = h["r0"] - 1
            while r > 0 and dark[r, c]:
                r -= 1
            apex = r + 1
            r = h["r1"]
            while r < dark.shape[0] - 1 and dark[r, c]:
                r += 1
            base = r
            height = base - apex
            # the base run may continue into a connecting line below; cap the ink below the hole by
            # the ink above it scaled by the triangle's geometry (base outline is the thinnest side)
            out.append({"col": h["col"], "row": (apex + base) / 2.0, "extra": height / 6.0,
                        "size": h["area"], "height": height, "hole_mid": (h["r0"] + h["r1"]) / 2.0})
    if kind == "triangle" and out:
        # where a vertical line (the dashed line at 100 %) or a connecting line runs through the
        # central column, the ink run is longer than a triangle: take the hole's middle plus the
        # median offset (outer middle - hole middle) of the regular triangles instead
        hmed = float(np.median([m["height"] for m in out]))
        regular = [m for m in out if abs(m["height"] - hmed) <= 0.15 * hmed]
        off = float(np.median([m["row"] - m["hole_mid"] for m in regular]))
        for m in out:
            if abs(m["height"] - hmed) > 0.15 * hmed:
                m["row"] = m["hole_mid"] + off
                m["height"] = hmed
                m["extra"] = hmed / 6.0 + 3.0
                m["irregular"] = True
    return out


def filled_squares(dark, frame, line_px=9):
    t0, t1, b0, b1, l0, l1, r0, r1 = frame
    inside = np.zeros_like(dark)
    inside[t1 + 1:b0, l1 + 1:r0] = True
    d = dark & inside
    first = ndi.binary_opening(d, structure=np.ones((2 * line_px + 3, 2 * line_px + 3), bool))
    lab, n = ndi.label(first)
    sides = []
    for sl in ndi.find_objects(lab):
        sides.append(min(sl[0].stop - sl[0].start, sl[1].stop - sl[1].start))
    if not sides:
        return []
    side = float(np.median(sides))
    k = max(3, int(round(0.6 * side)))
    op = ndi.binary_opening(d, structure=np.ones((k, k), bool))
    lab, n = ndi.label(op)
    out = []
    for i, sl in enumerate(ndi.find_objects(lab), start=1):
        h = sl[0].stop - sl[0].start
        w = sl[1].stop - sl[1].start
        if h < 0.7 * side or w < 0.7 * side:
            continue
        m = lab[sl] == i
        if h > 1.4 * side or w > 1.4 * side:
            # two touching squares: split into columns of one marker width
            nx = max(1, int(round(w / side)))
            for j in range(nx):
                sub = m[:, int(j * w / nx):int((j + 1) * w / nx)]
                if sub.sum() == 0:
                    continue
                cy, cx = ndi.center_of_mass(sub)
                out.append({"col": sl[1].start + int(j * w / nx) + cx + 0.5, "row": sl[0].start + cy + 0.5,
                            "extra": 0.0, "size": int(sub.sum()), "split": True})
            continue
        cy, cx = ndi.center_of_mass(m)
        out.append({"col": sl[1].start + cx + 0.5, "row": sl[0].start + cy + 0.5, "extra": 0.0,
                    "size": int(m.sum())})
    return out


def _template(dark, marks, half):
    """The marker's own shape, from its clean instances in this image: pixels dark in at least 80%
    of the instances (outline; connecting lines go in different directions and drop out) and pixels
    white in at least 80% (interior and surround)."""
    H, W = dark.shape
    stack = []
    for m in marks:
        r, c = int(round(m["row"])), int(round(m["col"]))
        if half <= r < H - half and half <= c < W - half:
            stack.append(dark[r - half:r + half + 1, c - half:c + half + 1])
    s = np.mean(stack, axis=0)
    ink = s >= 0.8
    # interior: white pixels enclosed by the outline
    white = s <= 0.2
    lab, _ = ndi.label(white)
    border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]])))
    interior = white & ~np.isin(lab, list(border))
    return ink, interior


def _match(dark, ink, interior, c, half_window, frame):
    """Best position of the template with its centre column within c +- half_window: the
    fraction of outline pixels that are dark minus half the fraction of interior pixels that are
    dark (a filled region scores 0.5, a marker partly covered by another one close to 1)."""
    from scipy.signal import fftconvolve
    t0, t1, b0, b1, l0, l1, r0, r1 = frame
    half = ink.shape[0] // 2
    ca, cb = int(c - half_window) - half, int(c + half_window) + half + 1
    ra, rb = t1 + 1, b0
    sub = dark[ra:rb, ca:cb].astype(float)
    s_ink = fftconvolve(sub, ink[::-1, ::-1].astype(float), mode="valid") / ink.sum()
    s_int = fftconvolve(sub, interior[::-1, ::-1].astype(float), mode="valid") / max(interior.sum(), 1)
    score = s_ink - 0.5 * s_int
    i, j = np.unravel_index(np.argmax(score), score.shape)
    return {"row": ra + i + half + 0.5, "col": ca + j + half + 0.5, "score": float(score[i, j]),
            "ink": float(s_ink[i, j]), "int": float(s_int[i, j])}


def read_series(image, at, kind, axis, x_labels, yl_labels, yr_labels=None, scan_px=3.0):
    cal, dark = calibrate(image, x_labels, yl_labels, yr_labels)
    ax, bx, mx, _ = cal["x"]
    ay, by, my, _ = cal[axis]
    frame = cal["frame"]
    if kind == "square":
        marks = filled_squares(dark, frame)
    else:
        marks = open_markers(dark, frame, kind)
    xs = [float(a) for a in at]
    spacing = (xs[1] - xs[0]) / ax if len(xs) > 1 else 50.0
    note0 = (f"x fit misfit {mx:.2f} px, {axis} fit misfit {my:.2f} px; "
             f"{x_labels[2]} x ticks, {(yl_labels if axis == 'yl' else yr_labels)[2]} y ticks")
    res = []
    for x in xs:
        c = (x - bx) / ax
        cands = [m for m in marks if abs(m["col"] - c) < 0.4 * abs(spacing)]
        if not cands:
            # a marker partly covered by another series' marker: match the marker's own template
            half = 30
            ink, interior = _template(dark, marks, half)
            f = _match(dark, ink, interior, c, 0.4 * abs(spacing), frame)
            if f["score"] < 0.65:
                res.append({"x": x, "y": None, "note": f"no {kind} marker found near this x (best template "
                            f"score {f['score']:.2f})"})
                continue
            extra = (marks[0].get("height", 0.0) / 6.0) if kind == "triangle" else 0.0
            cands = [{"col": f["col"], "row": f["row"], "extra": extra + scan_px, "size": 0}]
            note_t = (f"; covered by another marker: found by template match (outline {f['ink']:.2f} dark, "
                      f"interior {f['int']:.2f} dark), interval widened by one scan pixel")
        else:
            note_t = ""
        if len(cands) > 1:
            med = float(np.median([m["size"] for m in marks]))
            cands.sort(key=lambda m: (abs(m["size"] - med), abs(m["col"] - c)))
            note_m = f"; {len(cands)} candidates, the one closest in size to the median marker taken"
        else:
            note_m = ""
        m = cands[0]
        y = ay * m["row"] + by
        half_px = 1.5 * scan_px + 2 * my + m["extra"]
        lo = ay * (m["row"] + half_px) + by
        hi = ay * (m["row"] - half_px) + by
        lo, hi = min(lo, hi), max(lo, hi)
        xm = ax * m["col"] + bx
        note = note0 + f"; marker centre at x = {xm:.2f}" + note_m + note_t
        if m.get("irregular"):
            note += ("; a line runs through the triangle's central column: centre from its interior "
                     "plus the median offset of the other triangles, interval widened by one scan pixel")
        if abs(xm - x) > 0.5:
            note += " (off the requested x by more than 0.5)"
        res.append({"x": x, "y": float(y), "lo": float(lo), "hi": float(hi),
                    "px": [float(m["col"]), float(m["row"])],
                    "px_lo": float(m["row"] - half_px), "px_hi": float(m["row"] + half_px), "note": note})
    return res
