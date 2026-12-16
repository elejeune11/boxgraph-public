"""Shared reading code for the MATLAB plots of lortie2007 (Figs. 2-7). The figures are embedded
raster images, rendered from the PDF at the dpi of each reading.

Calibration, from the image only:
- the y axis is the band of columns (left half of the crop) whose ink (grey < 160) runs
  over 50% of the crop height; the x axis the band of rows (lower part) whose ink runs over
  50% of the width. Their inner edges are the plot's left and bottom borders;
- MATLAB ticks point into the plot. y ticks: rows where ink continues 15-80 px to the right of
  the y axis band; x ticks: columns where ink continues 15-80 px above the x axis band (the
  axis line is a few px thicker in places, JPEG blocks, so shorter marks are not ticks). Runs of
  such rows/columns are grouped and each group's centre is one tick; ticks are matched to the
  printed labels given by the caller on an even grid from the origin (a tick hidden under a
  curve is skipped, see _fit), the origin tick being the axis line itself when the lowest
  label sits at the corner;
- a straight line is fitted through (tick centre, label) on each axis; the largest residual in
  pixels (at least 1 px) is the calibration misfit, added to every interval.

The axis line itself and the origin: when the lowest label sits at the axis line, its tick is
not a separate mark; the inner edge of the other axis band is taken as its position.
"""

import numpy as np
from scipy import ndimage as ndi

DARK = 110
CLOSE_SAT = 35   # colour threshold for digit glyphs
CLOSE = 6        # px closing that joins a digit's strokes
AXIS_DARK = 160  # the axis lines and ticks: some figures (Fig. 5) draw them in dark grey


def gray(image):
    return image[..., :3].astype(float).mean(axis=2)


def _runs(v):
    d = np.diff(np.concatenate([[0], np.asarray(v, int), [0]]))
    return list(zip(np.flatnonzero(d == 1).tolist(), np.flatnonzero(d == -1).tolist()))


def _longest(v):
    return max([e - s for s, e in _runs(v)] or [0])


def axes_bands(ink):
    H, W = ink.shape
    colrun = np.array([_longest(ink[:, c]) for c in range(W)])
    cols = np.flatnonzero(colrun > 0.5 * H)
    cols = cols[cols < W / 2]
    c0 = int(cols.min())
    c1 = int(cols[cols - c0 < 40].max())
    rowrun = np.array([_longest(ink[r]) for r in range(H)])
    rows = np.flatnonzero(rowrun > 0.5 * W)
    rows = rows[rows > H / 2]
    r1 = int(rows.max())
    r0 = int(rows[r1 - rows < 40].min())
    return c0, c1, r0, r1


def _fit(pos, labels, name):
    """pos: tick centres, the first being the origin (lowest label). The labels are evenly
    spaced; a tick may be hidden under data. The step in pixels is the median gap over 300 px
    between found candidates (most adjacent ticks are found on every axis read here); each
    candidate is given the label k steps from the origin, k = round(gap / step). A candidate off
    the grid by over 4% of a step is dropped (a curve or glyph touching the axis); two ticks on
    one label, or fewer than three left, is an error."""
    pos = np.asarray(pos, float)
    labels = np.asarray(labels, float)
    gaps = np.abs(np.diff(pos))
    step = float(np.median(gaps[gaps > 300]))
    k = np.abs(pos - pos[0]) / step
    kr = np.round(k).astype(int)
    on = np.abs(k - kr) <= 0.04  # a candidate off the grid (a curve touching the axis) is not a tick
    pos, kr = pos[on], kr[on]
    if len(pos) < 3 or len(set(kr.tolist())) != len(kr) or kr.max() >= len(labels):
        raise RuntimeError(f"{name}: ticks {pos.tolist()} do not fall on a grid of {len(labels)} labels")
    v = labels[kr]
    b, a = np.polyfit(pos, v, 1)
    mis = float(np.max(np.abs((v - (a + b * pos)) / b)))
    return a, b, max(mis, 1.0)


def calibrate(image, x_labels, y_labels, x_origin_at_axis=True, y_origin_at_axis=True,
              tick_min=15, tick_max=80,y_range=None, x_range=None, y_top_hidden=False):
    """x_labels, y_labels: printed tick labels, lowest first. *_origin_at_axis: the lowest label
    sits where the axes meet (so its tick is the other axis line). A tick covered by data is
    simply missing; the others fix the scale (see _fit). y_top_hidden is kept for the callers
    and has no effect."""
    g = gray(image)
    ink = g < DARK
    H, W = ink.shape
    c0, c1, r0, r1 = axes_bands(g < AXIS_DARK)
    ink = g < AXIS_DARK
    # y ticks: ink to the right of the y axis band
    right = np.zeros(H, int)
    for r in range(H):
        n = 0
        while c1 + 1 + n < W and ink[r, c1 + 1 + n]:
            n += 1
        right[r] = n
    ok = (right >= tick_min) & (right <= tick_max)
    ok[r0 - 40:] = False  # a curve leaving the origin is not a tick
    if y_range is not None:
        ok[:y_range[0]] = False
        ok[y_range[1]:] = False
    yt = [(s + e - 1) / 2.0 for s, e in _runs(ok) if e - s < 40]
    yt = sorted(yt, reverse=True)
    if y_origin_at_axis:
        yt = [(r0 + r1) / 2.0] + yt
    ay, by, mis_y = _fit(yt, y_labels, "y")
    up = np.zeros(W, int)
    for c in range(W):
        n = 0
        while r0 - 1 - n >= 0 and ink[r0 - 1 - n, c]:
            n += 1
        up[c] = n
    ok = (up >= tick_min) & (up <= tick_max)
    ok[:c1 + 40] = False  # a curve leaving the origin is not a tick
    if x_range is not None:
        ok[:x_range[0]] = False
        ok[x_range[1]:] = False
    xt = [(s + e - 1) / 2.0 for s, e in _runs(ok) if e - s < 40]
    if x_origin_at_axis:
        xt = [(c0 + c1) / 2.0] + xt
    ax, bx, mis_x = _fit(xt, x_labels, "x")
    return dict(g=g, ink=ink, H=H, W=W, c0=c0, c1=c1, r0=r0, r1=r1, ax=ax, bx=bx, ay=ay, by=by,
                mis=max(mis_x, mis_y), xt=xt, yt=yt, lw=r1 - r0 + 1)


def col_of(cal, x):
    return (x - cal["ax"]) / cal["bx"]


def y_of(cal, row):
    return cal["ay"] + cal["by"] * row


def x_of(cal, col):
    return cal["ax"] + cal["bx"] * col


def hue_mask(image, which, sat=60):
    """Coloured pixels: 'red' (R high over G and B), 'green', 'blue'."""
    im = image[..., :3].astype(int)
    R, G, B = im[..., 0], im[..., 1], im[..., 2]
    if which == "red":
        return (R - G > sat) & (R - B > sat)
    if which == "green":
        return (G - R > sat) & (G - B > sat / 2)
    if which == "blue":
        return (B - R > sat) & (B - G > sat)
    raise ValueError(which)


def black_mask(image, dark=90, chroma=40):
    """Dark colourless ink: grey under `dark` and channels within `chroma` of one another. The
    dotted confidence bounds are lighter grey (about 110-200 even at a dot's core) and drop out;
    coloured glyphs too."""
    im = image[..., :3].astype(int)
    return (im.mean(axis=2) < dark) & (im.max(axis=2) - im.min(axis=2) < chroma)


def read_line(image, cal, mask, at, half=3, band=None, skip_ticks=False):
    """Read a curve at x positions: in a window of columns +/- half around each x, the longest
    run of the mask in each column (within band = (row_lo, row_hi) if given); the value is the
    mean row centre, the interval the run's half-thickness plus the spread over the window plus
    the calibration misfit. skip_ticks: for black curves, the 90 px above the x axis (where the
    black tick marks stand) are not searched."""
    out = []
    for x in at:
        c = col_of(cal, float(x))
        cs = range(int(round(c)) - half, int(round(c)) + half + 1)
        centres, halfs = [], []
        for cc in cs:
            if cc < 0 or cc >= cal["W"]:
                continue
            col = mask[:, cc].copy()
            if band is not None:
                col[:band[0]] = False
                col[band[1]:] = False
            col[cal["r0"] - (1 if not skip_ticks else 90):] = False
            runs = [(s, e) for s, e in _runs(col) if e - s >= 2]
            if not runs:
                continue
            s, e = max(runs, key=lambda t: t[1] - t[0])
            centres.append((s + e - 1) / 2.0)
            halfs.append((e - s) / 2.0)
        if not centres:
            out.append({"x": float(x), "y": None, "note": "curve not found at this column"})
            continue
        row = float(np.mean(centres))
        err = float(np.max(halfs)) + (max(centres) - min(centres)) / 2.0 + cal["mis"]
        y = y_of(cal, row)
        dy = abs(cal["by"]) * err
        out.append({"x": float(x), "y": float(y), "lo": float(y - dy), "hi": float(y + dy),
                    "px": [float(c), row], "px_lo": row - err, "px_hi": row + err,
                    "note": f"line centre at row {row:.1f}; +/- {err:.1f} px (half line width, "
                            f"spread over {len(centres)} columns, misfit {cal['mis']:.1f} px)"})
    return out


def read_dots(image, cal, which="blue", sat=60, erode=5, min_area=30):
    """Filled round markers of one colour drawn over a thin line of the same colour (Fig. 3):
    the colour mask eroded by `erode` px keeps only what is thicker than the line, i.e. the
    dots; each remaining component is one dot, its centre the centroid of the component grown
    back (dilated by the same amount and cut to the mask). The interval is the dot's radius
    (half its height) plus the calibration misfit."""
    m = hue_mask(image, which, sat)
    m[cal["r1"] + 1:, :] = False
    m[:, :cal["c0"]] = False
    core = ndi.binary_erosion(m, iterations=erode)
    lab, n = ndi.label(core)
    out = []
    for i in range(1, n + 1):
        blob = ndi.binary_dilation(lab == i, iterations=erode) & m
        rr, cc = np.nonzero(blob)
        if len(rr) < min_area:
            continue
        row, col = float(rr.mean()), float(cc.mean())
        rad = (rr.max() - rr.min() + 1) / 2.0
        err = rad + cal["mis"]
        y = y_of(cal, row)
        dy = abs(cal["by"]) * err
        out.append({"x": float(x_of(cal, col)), "y": float(y), "lo": float(y - dy), "hi": float(y + dy),
                    "px": [col, row], "px_lo": row - err, "px_hi": row + err,
                    "note": f"dot centre at column {col:.0f}, row {row:.0f}; +/- {err:.0f} px (dot radius, misfit)"})
    return sorted(out, key=lambda p: p["x"])


def digit_boxes(image, cal, which, sat=CLOSE_SAT, min_area=400, close=CLOSE):
    """Bounding boxes (r0, c0, r1, c1) of the digit glyphs of one colour inside the plot: the
    connected components of the colour mask (a weaker colour threshold than for lines, so the
    thin, JPEG-blurred strokes hold together), closed by `close` px so that a digit's strokes
    are one piece. Specks under min_area px are left out."""
    m = hue_mask(image, which, sat)
    m[cal["r0"] - 1:, :] = False
    m[:, :cal["c1"] + 2] = False
    # a black line drawn across a glyph cuts it in two: dark ink right next to the glyph's
    # colour counts as the glyph (only within 8 px, so the line itself is not followed far;
    # the closing below then bridges what is left of the cut)
    dark = gray(image) < 140
    m = m | (dark & ndi.binary_dilation(m, iterations=8))
    m = ndi.binary_closing(m, iterations=close) | m
    lab, n = ndi.label(m)
    boxes = []
    for i, sl in enumerate(ndi.find_objects(lab), start=1):
        if sl is None or int((lab[sl] == i).sum()) < min_area:
            continue
        boxes.append((sl[0].start, sl[1].start, sl[0].stop, sl[1].stop))
    return sorted(boxes, key=lambda b: (b[1], b[0]))


def numbers(boxes):
    """Group digit boxes into subject numbers. The digit height h is the median box height.
    - a box wider than 1.25 h or taller than 1.4 h is two or more glyphs drawn over or against
      each other: kept as one group, flagged 'overlap' (its subjects cannot be told apart);
    - a two-digit subject number (10-14) is a narrow '1' (width under 0.6 h: the blurred '1'
      is about 0.5 h wide; '7' is too, but no digit follows a lone '7' closely) followed, on
      overlapping rows (over 40% of h), by a box whose left edge is within -0.1 h to 0.5 h of
      the '1's right edge. If that box is itself an overlap, or a third digit follows as
      closely ('1' beside '13'), the group is an overlap of two subjects. Any
      other pair of adjacent digits (e.g. '9' then '3') is two subjects."""
    if not boxes:
        return [], 0.0
    h = float(np.median([b[2] - b[0] for b in boxes]))
    used = [False] * len(boxes)
    out = []
    for i, b in enumerate(boxes):
        if used[i]:
            continue
        used[i] = True
        r0, c0, r1, c1 = b
        w = c1 - c0
        if w > 1.25 * h or (r1 - r0) > 1.4 * h:
            out.append(dict(box=b, kind="overlap"))
            continue
        if w < 0.6 * h:
            best = None
            for j, d in enumerate(boxes):
                if used[j] or j == i:
                    continue
                ov = min(r1, d[2]) - max(r0, d[0])
                if ov > 0.4 * h and -0.1 * h <= d[1] - c1 < 0.5 * h:
                    if best is None or d[1] < boxes[best][1]:
                        best = j
            if best is not None:
                used[best] = True
                d = boxes[best]
                box = (min(r0, d[0]), c0, max(r1, d[2]), max(c1, d[3]))
                wide = (d[3] - d[1]) > 1.25 * h or (box[2] - box[0]) > 1.4 * h
                # a third digit right after a two-digit number ('1' then '13'): two subjects
                # side by side whose split cannot be told
                for k, e in enumerate(boxes):
                    if not used[k] and min(box[2], e[2]) - max(box[0], e[0]) > 0.4 * h \
                            and -0.1 * h <= e[1] - box[3] < 0.5 * h:
                        used[k] = True
                        box = (min(box[0], e[0]), box[1], max(box[2], e[2]), e[3])
                        wide = True
                        break
                out.append(dict(box=box, kind="overlap" if wide else "two digits"))
                continue
        out.append(dict(box=b, kind="one digit"))
    return out, h


def read_numbers(image, cal, which, anchor="left"):
    """Each subject number is one point. MATLAB's text() puts the data point at the text's left
    edge (default HorizontalAlignment 'left') and vertical middle ('middle'); anchor 'left'
    takes x at the glyph's left edge, 'centre' at its middle. y is the glyph's middle row, with
    an interval of half the digit height (where 'middle' falls within the text's extent) plus
    the calibration misfit. A group of overlapping glyphs (two subjects) is left out."""
    groups, h = numbers(digit_boxes(image, cal, which))
    out = []
    for g in groups:
        r0, c0, r1, c1 = g["box"]
        col = c0 if anchor == "left" else (c0 + c1) / 2.0
        row = (r0 + r1 - 1) / 2.0
        x = x_of(cal, col)
        if g["kind"] == "overlap":
            continue  # two subjects drawn over one another: neither can be read; left out
        err = h / 2.0 + cal["mis"]
        y = y_of(cal, row)
        dy = abs(cal["by"]) * err
        dx = abs(cal["bx"]) * ((c1 - c0) / 2.0 + cal["mis"])
        out.append({"x": float(x), "y": float(y), "lo": float(y - dy), "hi": float(y + dy),
                    "px": [float(col), row], "px_lo": row - err, "px_hi": row + err,
                    "note": f"{g['kind']} glyph, box columns {c0}-{c1}, rows {r0}-{r1}; x at the "
                            f"glyph's {anchor} edge, uncertain by about +/- {dx:.2g} (glyph half width)"})
    return sorted(out, key=lambda p: p["x"])
