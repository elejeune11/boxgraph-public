"""Shared reading code for the rupture-force histograms of evans2004 (Figs. 2, 4, Supp. Fig. 6B-C).

The figures are raster images embedded at about 150 dpi: at 1200 dpi one image pixel is a block
of about 8 x 8 rendered pixels (NATIVE). Every interval below is widened by that block.

Calibration, from the image:
  the x axis line is the lowest long dark row and carries the printed "0" of the y axis; the
  y axis line is the leftmost long line of ink (or of the magenta bin drawn over it).
  The other marks are the ticks the reading file names with their printed labels, each with a
  rough position that only sets a search window (+-WIN px); the tick itself is found in the
  image (see refine). Each axis is a straight line fitted to its marks; the misfit is reported
  and widens every interval.

Bars: each bar is a yellow fill between grey outlines; the bar's force is the centre of its
yellow run just above the axis line; its count is the top of the yellow fill, continued
upward across the black model curve where yellow resumes above it, plus half the outline.
The error bar is the dark stem rising from the bar top to its cap; its lower half is hidden
in the bar, so its lower end is taken as the mirror of the upper end.
Bars filled black (bonds that broke during the jump, Fig. 2 D-F) are read with `dark=True`.
The magenta first bin rises off scale (Fig. 2 legend) and is never read.
"""
import numpy as np

NATIVE = 8.0  # rendered pixels per image pixel of the embedded raster at 1200 dpi
WIN = 40  # half width of a tick's search window, px


def masks(image):
    im = image.astype(float)
    R, G, B = im[..., 0], im[..., 1], im[..., 2]
    mx, mn = im.max(axis=2), im.min(axis=2)
    # yellow, including pale edges blending toward grey; not the orange blur of the red curves
    yellow = (R > 185) & (G > 185) & (np.abs(R - G) < 20) & (np.minimum(R, G) - B > 20)
    dark = (mx < 150) & (mx - mn < 45)
    black = (mx < 70) & (mx - mn < 40)
    return yellow, dark, black


def _runs(v, gap=0):
    """(start, end exclusive) of True runs in v, bridging gaps up to `gap`."""
    out, s, last = [], None, None
    for i, x in enumerate(list(v) + [False] * (gap + 1)):
        if x:
            if s is None:
                s = i
            last = i
        elif s is not None and i - last > gap:
            out.append((s, last + 1))
            s = None
    return out


def axes(dark, ink_or_colour):
    H, W = dark.shape
    lens = {r: max((e - s for s, e in _runs(dark[r], gap=6)), default=0) for r in range(H // 2, H)}
    best_len = max(lens.values())
    best_r = max(r for r, n in lens.items() if n >= 0.9 * best_len)  # the lowest long line
    rows = [best_r]
    while rows[0] - 1 in lens and lens[rows[0] - 1] >= 0.8 * best_len:
        rows.insert(0, rows[0] - 1)
    xrow0, xrow1 = min(rows), max(rows)
    # the y axis: the leftmost long vertical line of ink; where the magenta first bin is drawn
    # over it (Fig. 2A), the bin's left edge
    ycol = None
    for c in range(W // 2):
        runs = _runs(ink_or_colour[:xrow1 + 1, c], gap=6)
        if max((e - s for s, e in runs), default=0) >= 0.4 * H:
            ycol = c
            break
    return (xrow0, xrow1), (ycol, ycol + int(NATIVE) - 1)


def _ticks(lengths, lo, hi):
    pos = [p for p in sorted(lengths) if lo <= lengths[p] <= hi]
    groups = _runs(np.isin(np.arange(max(pos) + 2 if pos else 1), pos))
    return [(s + e - 1) / 2.0 for s, e in groups if e - s <= 3 * NATIVE]


def calibrate(image, x_marks, y_marks):
    yellow, dark, black = masks(image)
    (xr0, xr1), (yc0, yc1) = axes(dark, image.astype(float).mean(axis=2) < 200)
    H, W = dark.shape
    x_axis_row = (xr0 + xr1) / 2.0
    y_axis_col = (yc0 + yc1) / 2.0
    # Ticks are faint in the blurred raster. Each tick the reading file names is searched for
    # in a window around a rough position (a search window, not a calibration): the tick's
    # position is the centroid of the ink, darker than the window's paper, in a band one and a
    # half image pixels wide against the axis line.
    gray = image.astype(float).mean(axis=2)

    def refine(profile, approx, lo_idx):
        d = profile.max() - profile  # darkness above the window's lightest
        if d.max() < 20:
            return None
        sel = d >= 0.5 * d.max()
        idx = np.arange(len(profile))[sel]
        # keep the run that holds the darkest point
        k = int(np.argmax(d))
        run = [k]
        while run[0] - 1 >= 0 and sel[run[0] - 1]:
            run.insert(0, run[0] - 1)
        while run[-1] + 1 < len(sel) and sel[run[-1] + 1]:
            run.append(run[-1] + 1)
        idx = np.array(run)
        return lo_idx + float((idx * d[idx]).sum() / d[idx].sum())

    xm = []  # the y axis is not used as the x zero: the magenta bin hides it in some panels
    for approx, value in x_marks:
        c0, c1 = int(approx - WIN), int(approx + WIN)
        prof = gray[xr1 + 1:xr1 + 1 + int(1.5 * NATIVE), c0:c1].mean(axis=0)
        p = refine(prof, approx, c0)
        if p is not None:
            xm.append((p, float(value)))
    ym = [(x_axis_row, 0.0)]
    for approx, value in y_marks:
        r0, r1 = int(approx - WIN), int(approx + WIN)
        prof = gray[r0:r1, yc0 - int(1.5 * NATIVE):yc0].mean(axis=1)
        p = refine(prof, approx, r0)
        if p is not None:
            ym.append((p, float(value)))
    if len(xm) < 2 or len(ym) < 2:
        raise RuntimeError(f"ticks not found: x {xm}, y {ym}")
    bx, ax = np.polyfit([p for p, _ in xm], [v for _, v in xm], 1)
    by, ay = np.polyfit([p for p, _ in ym], [v for _, v in ym], 1)
    mis_x = max(abs(p - (v - ax) / bx) for p, v in xm)
    mis_y = max(abs(p - (v - ay) / by) for p, v in ym)
    return {"x": (ax, bx), "y": (ay, by), "mis_x": mis_x, "mis_y": mis_y, "x_axis_row": x_axis_row,
            "xr": (xr0, xr1), "yc": (yc0, yc1), "xm": xm, "ym": ym, "masks": (yellow, dark, black)}


def _val(ab, p):
    return ab[0] + ab[1] * p


def _top_of_fill(fill, dark, cols, base, max_gap=25 * NATIVE):
    """Top row of a fill in these columns, rising from the base; crosses dark gaps (the model
    curve, an outline) if the fill resumes above them."""
    tops = []
    for c in cols:
        r = base
        top = None
        gap = 0
        while r > 0:
            if fill[r, c]:
                top = r
                gap = 0
            elif top is not None:  # count gaps only once the fill has begun (it may sit on a dark bin)
                gap += 1
                if gap > max_gap:  # the curve runs down a bar's column: allow a long gap
                    break
            r -= 1
        if top is not None:
            tops.append(top)
    return tops


def read_bars(image, x_marks, y_marks, dark_bars=False, x_min=None, x_max=None, max_y=None, grey_fill=False,
              min_w=1.5, native=8.0):
    # the size of one image pixel of the embedded raster at the rendering dpi: 8 px for the
    # article's figures, about 14 px for the coarser Supporting Fig. 6 (each run is its own process)
    global NATIVE
    NATIVE = float(native)
    cal = calibrate(image, x_marks, y_marks)
    yellow, dark, black = cal["masks"]
    fill = black if dark_bars else yellow
    if grey_fill:  # Fig. 2A draws its two small bars in mid grey
        im = image.astype(float)
        m = im.mean(axis=2)
        fill = (m > 120) & (m < 215) & (im.max(axis=2) - im.min(axis=2) < 30)
    xr0, xr1 = cal["xr"]
    yc1 = cal["yc"][1]
    base = int(xr0 - 2)
    paper = image.astype(float).min(axis=2) > 235
    ink = ~paper & ~fill & ~yellow  # outlines, the model curves, error bars, their blur
    # bars: columns holding fill anywhere above the axis line (a bar's foot may be covered by
    # the model curve or, in Fig. 2D-F, by a dark jump-phase bin)
    # the dark bins stand on the axis line: look for them just above it, below the black curve
    top_band = max(0, base - int(1.5 * NATIVE)) if dark_bars else 0
    band = fill[top_band:base + 1, yc1 + 2:].any(axis=0)
    # a bar's yellow is 1.5 to 4 image pixels wide (one in Fig. 4E-F, where `min_w` is 1);
    # narrower slivers are blur between bars
    runs = [(s + yc1 + 2, e + yc1 + 2) for s, e in _runs(band, gap=1) if e - s >= min_w * NATIVE - 1]
    ay, by = cal["y"]
    ax, bx = cal["x"]
    per_px = abs(by)
    out = []
    for s, e in runs:
        xc = (s + e - 1) / 2.0
        x = _val(cal["x"], xc)
        if (x_min is not None and x < x_min) or (x_max is not None and x > x_max):
            continue
        cols = list(range(s, e))
        # a dark bin is never hidden: its fill must be continuous
        tc = _top_of_fill(fill, dark, cols, base, max_gap=2 * NATIVE if dark_bars else 25 * NATIVE)
        if not tc:
            continue
        # the model curve only hides fill, never adds it: the bar top is the highest fill top
        # that a second column confirms (one stray column is blur)
        tops = sorted(tc)
        top_fill = float(tops[min(1, len(tops) - 1)])
        if dark_bars:  # a dark bin is solid and never hidden; its dark outline columns run higher
            top_fill = float(np.median(tops))

        # the ink lying across the bar directly above the fill: the bar's outline, or the curve
        # lying on the bar top. Rows where ink covers at least 80% of the bar's width count; an
        # error-bar stem (with its blur) is narrower and ends the count.
        # (a bar only one image pixel wide is measured with its outlines, so a stem cannot fill it)
        pad = int(NATIVE) if min_w < 1.5 else 0
        n, k = 0, 0
        while top_fill - 1 - k > 0 and k < 12 * NATIVE:
            if ink[int(top_fill) - 1 - k, s - pad:e + pad].mean() >= 0.8:
                n = k + 1
            elif k - n > 2:
                break
            k += 1
        mis = cal["mis_y"]
        stem_top = None
        if not dark_bars:
            # error bar: climb the ink at the bar's centre from the fill top; the cap is the
            # topmost row on that climb where ink spans the cap's width (a stem or a steep
            # curve is narrow; a cap is about three image pixels wide). The climb must end at
            # the cap: a climb that runs on up a steep curve finds no cap.
            c0, c1 = int(xc - NATIVE), int(xc + NATIVE) + 1
            w0, w1 = int(xc - 1.5 * NATIVE), int(xc + 1.5 * NATIVE) + 1
            r = int(top_fill - 1)
            g, last, wide = 0, None, None
            while r > 0:
                if ink[r, c0:c1].any():
                    g, last = 0, r
                    if ink[r, w0:w1].mean() > 0.75:
                        wide = r
                else:
                    g += 1
                    if g > NATIVE / 2:
                        break
                r -= 1
            if wide is not None and wide - last <= 1.5 * NATIVE and top_fill - wide > 1.5 * NATIVE:
                stem_top = wide
                # the bar top cannot lie above the cap's lower edge
                n = int(min(n, top_fill - (stem_top + NATIVE)))
        # the bar top lies somewhere in the ink above the fill (outline, shading, curve): the
        # value is the middle of that span and the interval spans it, widened by half an image
        # pixel and the calibration misfit
        n = max(n, 1)
        top_row = top_fill - n / 2.0
        lo_px, hi_px = top_fill + NATIVE / 2 + mis, top_fill - n - NATIVE / 2 - mis
        if n <= 3 * NATIVE:
            note = f"bar top in the outline above the yellow fill ({n} px)"
        else:
            note = f"bar top hidden under the model curve or an error-bar stem ({n} px); value mid-span"
        y = _val(cal["y"], top_row)
        lo, hi = _val(cal["y"], lo_px), _val(cal["y"], hi_px)
        rec = {"x": x, "y": y, "lo": lo, "hi": hi, "px": [xc, top_row],
               "px_lo": hi_px, "px_hi": lo_px, "note": note}
        if not dark_bars:
            if stem_top is not None:
                cap = stem_top + NATIVE / 2.0  # centre of a cap one image pixel thick
                bhi = _val(cal["y"], cap)
                blo = 2 * y - bhi
                w = (NATIVE / 2 + cal["mis_y"]) * per_px
                rec.update(bar_hi=bhi, bar_lo=blo, bar_hi_outer=bhi + w, bar_lo_outer=blo - w)
                rec["note"] += "; error bar: upper end at the cap, lower end hidden in the bar (mirrored)"
            else:
                rec["note"] += "; no error bar above the bar top"
        if max_y is not None and y > max_y:
            continue
        out.append(rec)
    return out
