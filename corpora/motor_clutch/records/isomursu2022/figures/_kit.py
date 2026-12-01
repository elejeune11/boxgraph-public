"""Shared reading code for the figures of isomursu2022.

Each reading file in this folder names one panel, the printed tick labels it
matched and the series it wants, and calls a function here.  Everything else
comes from the image.

  calibration  boxgraph.digitize.find_axes finds the plot spines and the major
               tick marks; the labelled ticks are matched in pixel order to the
               printed labels given by the reading file (the only values typed
               in from the paper).  A linear or log10 fit of pixel against
               value is the calibration; its misfit (at least half a pixel)
               enters every interval.
  ring markers (vector plots of the article: circles with a black outline)
               black ink is gray < `ink`; a marker's inside is a hole of the
               black mask that is round (fill >= 0.6 of its bounding box, aspect
               within 0.75-1.33) and of marker size.  Its centre is the hole's
               centroid; its fill colour (mean RGB of the hole) names its
               series.  Interval: 0.5 px + 2% of the marker diameter + misfit.
  diamonds     the same, with `min_fill` 0.45 (a diamond fills half its box).
  legend       markers in a given top fraction of the plot box are the legend's.
  partial      (a marker partly covered by another) the visible part of its fill
               colour (within `rgb_tol`) is a blob smaller than a whole hole; its
               centre is the centre of a circle of the series' own hole radius
               (the median of its whole markers) that passes through most of the
               blob's edge pixels (a grid search); interval 3 px + misfit.  A
               marker whose fill is wholly hidden is reported as not read.
  lines        (a line of one colour, read at x positions) the pixels within
               `tol` (RGB distance) of the line colour in the column of x; the
               value is the middle of their run, its interval the run's half
               length (line thickness, and steepness where the line turns) plus
               the misfit.  Several runs in the column: the longest, said so.
  mean lines   (scatter plots with a mean or median line and error whiskers per
               category) a line is a connected set of black pixels lying in
               horizontal black runs at least `min_len` px long.  A mean line has a
               vertical stem crossing its centre column (black above and below);
               walking the stem up and down (gaps up to 6 px bridged, for points
               drawn over it) leads to the caps, the lines at the stem's ends.
               Brackets of significance tests have no stem at their centre.
               Categories are numbered 1, 2, ... from the left.  Value: the mean line's middle row;
               interval its half thickness + misfit; bar ends the caps' middle rows,
               widened by their half thickness + misfit.
  raster axes  (`raster=True`, the Supplementary figures: embedded images whose
               ticks are thicker than find_axes accepts) the y spine is the
               longest vertical black run in the left half, the x spine the
               longest horizontal run in the bottom half; ticks are row (column)
               groups with a black run of 8-120 px leaving the spine outwards
               (or inwards, where there are more such);
               only ticks at least 75% as long as the longest are labelled ticks
               (minor ticks of a log axis are shorter).  The plot box spans the
               two spines' runs.
  y ticks      (`left_ticks`, for broken or unusual axes) the y spine is the longest
               vertical black run in the left part of the image; ticks are the row
               groups with a black run of 8-120 px leaving the spine to the left.
  crowding     (`others`) a marker with another marker of any colour in its column
               (within one diameter across, four down or up) has its bar left
               unread: the caps of the two cannot be told apart.  `crowd_rgb` adds
               the visible fill of other series' covered markers to the check.
  colour markers (`read_colour_markers`: small filled or open markers drawn in a
               colour, joined by lines of that colour) the pixels within `tol` of
               the colour, holes filled (an open marker becomes solid), then a
               morphological opening by a disc of radius `open_r` removes the
               joining lines and error-bar stems; each remaining blob of marker
               size is a point at its centroid.  Interval: a quarter of the blob
               height + misfit.  Error bars are not read here.
  bars         (`read_bars`, outlined bars) a bar's top is a horizontal black line
               (at least `min_len` px) with black vertical edges running down from
               both of its ends to the x spine (within 12 px of it); the value is
               the top line's middle row, interval its half thickness + misfit.
               Bars are numbered 1, 2, ... from the left.  With `whiskers`, the
               error bar is the black stem rising from the top's centre to a cap
               (a horizontal black run crossing the column); the lower half is
               hidden in the bar and is taken as the mirror of the upper.
  box plots    (`read_boxes`) the black horizontal lines of at least `min_len` px
               are grouped by centre column (within `min_len`/2); a box is a group
               with three lines of the box's width (within 15%): its top edge, the
               median and its bottom edge, the median being the middle one.  The
               whisker caps are the group's shorter lines (< 70% of the box width),
               topmost and bottommost: the minimum and maximum, read as the range.
               Boxes are numbered from the left; `pick` (start, step) keeps every
               step-th box, for two series side by side.
  error bars   from the marker's centre column, the black run above (below)
               the ring is the stem; it is an error bar only if its end carries
               a cap, a horizontal black run crossing the column by at least
               15% of the marker diameter on both sides.  The end is the cap's
               middle row; the outer interval widens it by half the cap
               thickness plus the misfit.  Without a stem and cap the bar is
               hidden in the marker and is reported as at most the marker.
"""
import math

import numpy as np
from scipy import ndimage as ndi

from boxgraph import digitize as dg


class RasterAxes:
    def __init__(self, box, x_ticks, y_ticks):
        self.box, self.x_ticks, self.y_ticks = box, x_ticks, y_ticks


def _spine_ticks(k, along_rows):
    """Spine (index, run start, run end) and its ticks (position, length) for a mask k
    whose spine runs along axis 0 (a y spine; for an x spine pass k.T flipped)."""
    H, W = k.shape
    best = None
    for c in range(W // 2):
        n, a, b = dg._longest_run(k[:, c], gap=0)
        if best is None or n > best[0]:
            best = (n, c, a, b)
    _, c, a, b = best
    while c > 0 and k[a:b + 1, c - 1].mean() > 0.9:
        c -= 1
    ci = c
    while ci + 1 < W and k[a:b + 1, ci + 1].mean() > 0.9:
        ci += 1     # inner edge of the spine

    def side(step, start):
        lens = {}
        for r in range(max(0, a - 5), min(H, b + 6)):
            n = 0
            while 0 <= start + step * n < W and k[r, start + step * n]:
                n += 1
            if 8 <= n <= 120:
                lens[r] = n
        groups = dg._runs(np.array(sorted(lens))) if lens else []
        return [((g0 + g1 + 1) / 2, max(lens[q] for q in range(g0, g1 + 1))) for g0, g1 in groups]
    out_t, in_t = side(-1, c - 1), side(+1, ci + 1)
    ticks = out_t if len(out_t) >= len(in_t) else in_t   # outward ticks, or inward (MATLAB style)
    return c, a, b, ticks


def raster_axes(img, ink=130):
    k = gray(img) < ink
    yc, ya, yb, yt = _spine_ticks(k, True)
    # x spine: rotate so that it becomes a left spine (bottom of the image to the left)
    kr = np.rot90(k, -1)          # rows of kr = columns of k; column j of kr = row H-1-j of k
    xc, xa, xb, xt = _spine_ticks(kr, True)
    H = k.shape[0]
    xrow = H - 1 - xc
    # keep the long (labelled) ticks
    def major(t):
        if not t:
            return []
        lens = sorted(n for _, n in t)
        m = lens[-1]
        if len(lens) > 2 and lens[-2] < 0.75 * m and m > 2 * lens[len(lens) // 2]:
            m = float(np.median(lens))   # one long run (a line meeting the spine) is no tick length
        return [p for p, n in t if n >= 0.75 * m]
    box = (yc + 1.0, float(ya), float(xb), float(xrow))
    return RasterAxes(box, major(xt), major(yt))


def calibrate(img, xlabels, ylabels, xscale="linear", yscale="linear", dark=None, raster=False):
    """Axes from the image; `xlabels` None for a categorical x axis.  Labels are given
    in increasing pixel order (left to right, top to bottom)."""
    fa = raster_axes(img) if raster else dg.find_axes(img, dark=dark)
    yt = sorted(fa.y_ticks)
    if len(yt) != len(ylabels):
        raise dg.CalibrationError(f"found {len(yt)} labelled y ticks, expected {len(ylabels)}: {yt}")
    yax = dg.Axis(yscale, [(p, float(v)) for p, v in zip(yt, ylabels)])
    xax = None
    if xlabels is not None:
        xt = sorted(fa.x_ticks)
        if len(xt) != len(xlabels):
            raise dg.CalibrationError(f"found {len(xt)} labelled x ticks, expected {len(xlabels)}: {xt}")
        xax = dg.Axis(xscale, [(p, float(v)) for p, v in zip(xt, xlabels)])
    return fa, xax, yax


def misfit(ax):
    return max(ax.residual_px, 0.5)


def interval(ax, p, half):
    a, b = ax.to_value(p - half), ax.to_value(p + half)
    return ax.to_value(p), min(a, b), max(a, b)


def gray(img):
    return img.astype(float).mean(axis=2)


def ring_markers(img, box, ink=70, dmin=30, dmax=200, min_fill=0.6):
    """Round holes of the black mask inside `box`: [(row, col, diameter, rgb, hole mask slice)]."""
    k = gray(img) < ink
    k = dg._restrict(k, box, inset=3)
    inner = np.zeros_like(k)
    c0, r0, c1, r1 = [int(v) for v in box]
    inner[r0 + 3:r1 - 3, c0 + 3:c1 - 3] = True
    holes = ndi.binary_fill_holes(k) & ~k & inner
    lab, _ = ndi.label(holes)
    out = []
    for i, sl in enumerate(ndi.find_objects(lab)):
        h = sl[0].stop - sl[0].start
        w = sl[1].stop - sl[1].start
        if not (dmin <= h <= dmax and dmin <= w <= dmax and 0.75 <= h / w <= 1.33):
            continue
        m = lab[sl] == i + 1
        if m.sum() < min_fill * h * w:
            continue
        rr, cc = np.nonzero(m)
        rc, ccen = sl[0].start + rr.mean(), sl[1].start + cc.mean()
        rgb = img[sl][m].reshape(-1, 3).mean(axis=0)
        out.append((float(rc), float(ccen), float((h + w) / 2), rgb))
    return out


def _ring_thickness(k, r, c, d):
    """The ring's thickness: the shortest black run met going out from the centre
    in six directions (left, right and the four diagonals; a joining line or an
    error bar lengthens the run in its own direction only)."""
    runs = []
    for dr, dc in [(0, -1), (0, 1), (-1, -1), (-1, 1), (1, -1), (1, 1)]:
        s = math.hypot(dr, dc)
        i = 0
        while i < 2 * d and not k[int(round(r + dr * i)), int(round(c + dc * i))]:
            i += 1
        n = 0
        while n < 2 * d and k[int(round(r + dr * (i + n))), int(round(c + dc * (i + n)))]:
            n += 1
        runs.append(n * s)
    return max(1, int(round(min(runs))))


def bar_end(k, r, c, d, step, t):
    """Row of the cap at the end of the error bar above (step -1) or below (+1) a
    marker centred at (r, c) of diameter d and ring thickness t; None if hidden."""
    col = int(round(c))
    rr = int(round(r))
    H = k.shape[0]
    # leave the hole
    while 0 < rr < H - 1 and not k[rr, col - 1:col + 2].any():
        rr += step
    start = rr
    while 0 < rr < H - 1 and k[rr, col - 1:col + 2].any():
        rr += step
    end = rr - step
    if abs(end - start) + 1 < t + 3 or abs(end - r) < d / 2 + 1.5 * t:
        return None   # no stem, or only the ring's own edge (a cap is at least half a ring thick)
    ring_outer = start + step * (t - 1)
    side = max(3, int(0.25 * d))
    caprows = []
    for q in range(end - step * int(2 * t), end + step, step):
        if not (0 <= q < H) or (q - ring_outer) * step < 2:
            continue
        row = k[q]
        if row[col - side:col + side + 1].all():
            caprows.append(q)
    if not caprows:
        return None
    # the cap is the contiguous group of cap rows nearest the end
    caprows = sorted(caprows)
    grp = dg._runs(np.array(caprows))
    g = max(grp, key=lambda x: x[1]) if step > 0 else min(grp, key=lambda x: x[0])
    return (g[0] + g[1]) / 2 + 0.5, g[1] - g[0] + 1


def read_ring_markers(img, xlabels, ylabels, xscale="linear", yscale="linear", rgb=None, rgb_tol=40,
                      ink=70, dmin=30, dmax=200, bars=True, categorical=False, min_fill=0.6, legend=False,
                      partial=False, others=False, crowd_rgb=(), raster=False, legend_box=None):
    """Ring markers (optionally of one fill colour `rgb`), each with its error bar.  With
    `legend` (a fraction), markers in that top fraction of the plot box are the legend's and are left out."""
    fa, xax, yax = calibrate(img, xlabels, ylabels, xscale, yscale, raster=raster)
    ms = ring_markers(img, fa.box, ink=ink, dmin=dmin, dmax=dmax, min_fill=min_fill)
    if legend:   # a fraction of the box height at its top holds the legend
        top = fa.box[1] + legend * (fa.box[3] - fa.box[1])
        ms = [m for m in ms if m[0] > top]
    if legend_box:   # (x0, y0, x1, y1) as fractions of the plot box: the legend's corner
        b0, b1, b2, b3 = fa.box
        lx0, ly0, lx1, ly1 = legend_box
        ms = [m for m in ms if not (b0 + lx0 * (b2 - b0) <= m[1] <= b0 + lx1 * (b2 - b0)
                                    and b1 + ly0 * (b3 - b1) <= m[0] <= b1 + ly1 * (b3 - b1))]
    if rgb is not None:
        ms = [m for m in ms if np.abs(m[3] - np.array(rgb, float)).max() <= rgb_tol]
    k = gray(img) < ink
    out = []
    covered = []
    if partial and rgb is not None and ms:
        # fill-colour blobs of a marker partly covered by another (not inside a whole marker)
        dmed = float(np.median([m[2] for m in ms]))
        fill = dg._restrict(dg.color_mask(img, rgb, rgb_tol), fa.box, inset=3)
        lab, _ = ndi.label(fill)
        area = math.pi * dmed ** 2 / 4
        for i, sl in enumerate(ndi.find_objects(lab)):
            blob = lab[sl] == i + 1
            rr, cc = np.nonzero(blob)
            rc, c0 = sl[0].start + rr.mean(), sl[1].start + cc.mean()
            if not (0.08 * area <= blob.sum() <= 0.9 * area):
                continue
            if any(math.hypot(rc - m[0], c0 - m[1]) < m[2] for m in ms):
                continue
            if legend and rc < fa.box[1] + legend * (fa.box[3] - fa.box[1]):
                continue
            # a marker's visible fill is bordered by black ink (its own ring and the covering
            # marker's) along most of its edge; a dash of a coloured line or a pale point is not
            edge = blob & ~ndi.binary_erosion(blob)
            kk = ndi.binary_dilation(k[sl], iterations=3)
            if (edge & kk).sum() < 0.6 * edge.sum():
                continue
            fit = _fit_fixed_circle(blob, dmed / 2)
            if fit is None:
                continue
            cand = (sl[0].start + fit[1], sl[1].start + fit[2], dmed, None, int(blob.sum()))
            near = [q for q in covered if math.hypot(q[0] - cand[0], q[1] - cand[1]) < dmed / 2]
            if near and near[0][4] >= cand[4]:
                continue
            covered = [q for q in covered if q not in near] + [cand]
    covered = [q[:4] for q in covered]
    ms = sorted(ms + covered, key=lambda m: m[1])
    crowded = set()
    if others:   # markers of every colour: a bar in a column shared with another marker is not read
        allm = ring_markers(img, fa.box, ink=ink, dmin=dmin, dmax=dmax, min_fill=min_fill) + covered
        for rgb2 in crowd_rgb:   # visible fill of covered markers of the other series
            lab2, _ = ndi.label(dg._restrict(dg.color_mask(img, rgb2, rgb_tol), fa.box, inset=3))
            for j, sl in enumerate(ndi.find_objects(lab2)):
                n = (lab2[sl] == j + 1).sum()
                if ms and n >= 0.02 * math.pi * float(np.median([m[2] for m in ms])) ** 2 / 4:
                    allm.append(((sl[0].start + sl[0].stop) / 2, (sl[1].start + sl[1].stop) / 2, 0, None))
        for i, m in enumerate(ms):
            if any(abs(o[1] - m[1]) < m[2] and 1.0 < abs(o[0] - m[0]) < 4 * m[2] for o in allm):
                crowded.add(i)
    for i, (r, c, d, col) in enumerate(ms):
        hit = col is not None
        half = (0.5 + 0.02 * d if hit else 0.25 * d) + misfit(yax)
        y, lo, hi = interval(yax, r, half)
        x = (i + 1) if categorical else xax.to_value(c)
        rd = {"x": x, "y": y, "lo": lo, "hi": hi, "px": [c, r],
              "note": (f"marker {d:.0f} px, fill rgb {tuple(int(v) for v in col)}" if hit else
                       f"partly covered marker: circle of the markers' median size fitted to its visible fill")}
        if not hit:
            t = 0.15 * d
            top, bot = r - d / 2 - t, r + d / 2 + t
            rd["bar_hi"], rd["bar_lo"] = yax.to_value(top), yax.to_value(bot)
            rd["bar_hi_outer"], rd["bar_lo_outer"] = rd["bar_hi"], rd["bar_lo"]
            rd["note"] += "; error bar not read (covered): given as the marker's extent"
        elif i in crowded:
            top, bot = r - d / 2, r + d / 2
            rd["bar_hi"], rd["bar_lo"] = yax.to_value(top), yax.to_value(bot)
            rd["bar_hi_outer"], rd["bar_lo_outer"] = rd["bar_hi"], rd["bar_lo"]
            rd["note"] += ("; error bar not read: another marker shares this column, so the caps "
                           "cannot be told apart (given as the marker's extent)")
        elif bars:
            t = _ring_thickness(k, r, c, d)
            up = bar_end(k, r, c, d, -1, t)
            dn = bar_end(k, r, c, d, +1, t)
            if up and dn:
                (ru, tu), (rl, tl) = up, dn
                rd["bar_hi"], rd["bar_lo"] = yax.to_value(ru), yax.to_value(rl)
                wu, wl = tu / 2 + misfit(yax), tl / 2 + misfit(yax)
                rd["bar_hi_outer"] = max(yax.to_value(ru - wu), yax.to_value(ru + wu))
                rd["bar_lo_outer"] = min(yax.to_value(rl - wl), yax.to_value(rl + wl))
                rd["px_lo"], rd["px_hi"] = ru, rl
                rd["note"] += f"; caps at rows {ru:.1f} and {rl:.1f}"
            else:
                top, bot = r - d / 2 - t, r + d / 2 + t
                rd["bar_hi"], rd["bar_lo"] = yax.to_value(top), yax.to_value(bot)
                rd["bar_hi_outer"], rd["bar_lo_outer"] = rd["bar_hi"], rd["bar_lo"]
                rd["note"] += "; error bar hidden in the marker: at most the marker"
        out.append(rd)
    return out


def _fit_fixed_circle(blob, R):
    """Centre (row, col) of the circle of radius R through most edge pixels of a blob."""
    edge = blob & ~ndi.binary_erosion(blob)
    er, ec = np.nonzero(edge)
    rr, cc = np.nonzero(blob)
    best = None
    for r0 in np.arange(rr.min() - R, rr.max() + R + 1, 0.5):
        for c0 in np.arange(cc.min() - R, cc.max() + R + 1, 0.5):
            # the blob must lie inside the circle
            if ((rr - r0) ** 2 + (cc - c0) ** 2).max() > (R + 1.5) ** 2:
                continue
            n = (np.abs(np.hypot(er - r0, ec - c0) - R) <= 1.5).sum()
            if best is None or n > best[0]:
                best = (n, r0, c0)
    return best


def read_series(img, xlabels, ylabels, at, rgb, xscale="linear", yscale="linear", rgb_tol=30,
                ink=70, dmin=30, dmax=200, x_tol_px=25, min_frac=0.08):
    """One colour series read at the x positions `at` (printed values): a whole ring
    marker where there is one, else the visible part of a covered marker; error bars
    as in read_ring_markers."""
    fa, xax, yax = calibrate(img, xlabels, ylabels, xscale, yscale)
    whole = [m for m in ring_markers(img, fa.box, ink=ink, dmin=dmin, dmax=dmax)
             if np.abs(m[3] - np.array(rgb, float)).max() <= rgb_tol]
    full = [m for m in ring_markers(img, fa.box, ink=ink, dmin=dmin, dmax=dmax)]
    dmed = float(np.median([m[2] for m in full]))
    whole = [m for m in whole if m[2] >= 0.95 * dmed]
    k = gray(img) < ink
    fill = dg._restrict(dg.color_mask(img, rgb, rgb_tol), fa.box, inset=3)
    lab, _ = ndi.label(fill)
    out = []
    for a in at:
        x = float(a)
        col = xax.to_pixel(x)
        hit = [m for m in whole if abs(m[1] - col) <= x_tol_px]
        if hit:
            r, c, d, cl = min(hit, key=lambda m: abs(m[1] - col))
            half = 0.5 + 0.02 * d + misfit(yax)
            note = f"whole marker {d:.0f} px"
        else:
            cand = []
            for i, sl in enumerate(ndi.find_objects(lab)):
                cc0 = (sl[1].start + sl[1].stop) / 2
                if abs(cc0 - col) > dmed / 2 + x_tol_px:
                    continue
                blob = lab[sl] == i + 1
                if not (min_frac * math.pi * dmed ** 2 / 4 <= blob.sum() <= 1.05 * math.pi * dmed ** 2 / 4):
                    continue
                cand.append((blob.sum(), sl, blob))
            if not cand:
                out.append({"x": x, "y": None, "note": "no marker of this colour here: wholly hidden behind another marker"})
                continue
            _, sl, blob = max(cand, key=lambda t: t[0])
            fit = _fit_fixed_circle(blob, dmed / 2)
            r, c = sl[0].start + fit[1], sl[1].start + fit[2]
            d = dmed
            half = 3.0 + misfit(yax)
            note = f"partly covered marker: circle of radius {dmed / 2:.1f} px fitted to {int(blob.sum())} visible fill pixels"
        y, lo, hi = interval(yax, r, half)
        rd = {"x": x, "y": y, "lo": lo, "hi": hi, "px": [c, r], "note": note}
        t = _ring_thickness(k, r, c, d) if hit else 0.15 * d
        up = bar_end(k, r, c, d, -1, t) if hit else None
        dn = bar_end(k, r, c, d, +1, t) if hit else None
        if not hit:
            rd["note"] += "; error bar not read (the covering marker's ring would be taken for it): the bar is given as the marker's extent"
        if up and dn:
            (ru, tu), (rl, tl) = up, dn
            rd["bar_hi"], rd["bar_lo"] = yax.to_value(ru), yax.to_value(rl)
            wu, wl = tu / 2 + misfit(yax), tl / 2 + misfit(yax)
            rd["bar_hi_outer"] = max(yax.to_value(ru - wu), yax.to_value(ru + wu))
            rd["bar_lo_outer"] = min(yax.to_value(rl - wl), yax.to_value(rl + wl))
            rd["px_lo"], rd["px_hi"] = ru, rl
            rd["note"] += f"; caps at rows {ru:.1f} and {rl:.1f}"
        else:
            top, bot = r - d / 2 - t, r + d / 2 + t
            rd["bar_hi"], rd["bar_lo"] = yax.to_value(top), yax.to_value(bot)
            rd["bar_hi_outer"], rd["bar_lo_outer"] = rd["bar_hi"], rd["bar_lo"]
            if hit:
                rd["note"] += "; error bar hidden in the marker: at most the marker"
        out.append(rd)
    return out


def read_line(img, xlabels, ylabels, at, rgb, tol=40, xscale="linear", yscale="linear", box_inset=4, raster=False):
    """A line of one colour read at the x positions `at`."""
    fa, xax, yax = calibrate(img, xlabels, ylabels, xscale, yscale, raster=raster)
    m = dg._restrict(dg.color_mask(img, rgb, tol), fa.box, inset=box_inset)
    out = []
    for a in at:
        x = float(a)
        col = int(round(xax.to_pixel(x)))
        rows = np.nonzero(m[:, col])[0]
        if len(rows) == 0:
            out.append({"x": x, "y": None, "note": "no pixel of the line colour in this column"})
            continue
        runs = dg._runs(rows)
        s, e = max(runs, key=lambda q: q[1] - q[0])
        r = (s + e + 1) / 2
        half = (e - s + 1) / 2 + misfit(yax)
        y, lo, hi = interval(yax, r, half)
        note = f"line run rows {s}-{e}" + (f"; {len(runs)} runs in the column, the longest taken" if len(runs) > 1 else "")
        out.append({"x": x, "y": y, "lo": lo, "hi": hi, "px": [float(col), r], "note": note})
    return out


def left_ticks(img, ink=100, frac=0.5):
    """Rows of the tick marks left of the y spine, top to bottom, and the spine column."""
    k = gray(img) < ink
    H, W = k.shape
    best = None
    for c in range(int(W * frac)):
        n, a, b = dg._longest_run(k[:, c], gap=0)
        if best is None or n > best[0]:
            best = (n, c, a, b)
    _, c, a, b = best
    while c > 0 and k[a:b + 1, c - 1].mean() > 0.9:
        c -= 1     # outer edge of the spine
    rows = []
    for r in range(max(0, a - 5), min(H, b + 6)):
        n = 0
        while c - 1 - n >= 0 and k[r, c - 1 - n]:
            n += 1
        if 8 <= n <= 120:
            rows.append(r)
    groups = dg._runs(np.array(rows)) if rows else []
    return [(g0 + g1 + 1) / 2 for g0, g1 in groups], c


def y_axis_left(img, ylabels, which="all", yscale="linear", ink=100):
    """A y axis from the left tick marks; `ylabels` top to bottom match the first or last
    ticks (`which` 'first' or 'last', for a broken axis) or all of them."""
    t, _ = left_ticks(img, ink=ink)
    n = len(ylabels)
    if which == "all" and len(t) != n:
        raise dg.CalibrationError(f"found {len(t)} y ticks, expected {n}: {t}")
    t = t[:n] if which == "first" else t[-n:]
    return dg.Axis(yscale, [(p, float(v)) for p, v in zip(t, ylabels)])


def hlines(img, min_len, ink=100, box=None):
    """Lines made of horizontal black runs at least min_len px long: dicts with row (middle),
    thick, c0, c1, cc (centre column)."""
    k = gray(img) < ink
    if box is not None:
        k = dg._restrict(k, box, inset=3)
    h = np.zeros_like(k)
    for r in range(k.shape[0]):
        row = k[r]
        if row.sum() < min_len:
            continue
        idx = np.nonzero(row)[0]
        for a, b in dg._runs(idx):
            if b - a + 1 >= min_len:
                h[r, a:b + 1] = True
    lab, _ = ndi.label(h)
    out = []
    for i, sl in enumerate(ndi.find_objects(lab)):
        rr, cc = np.nonzero(lab[sl] == i + 1)
        out.append({"row": sl[0].start + (rr.min() + rr.max() + 1) / 2, "thick": rr.max() - rr.min() + 1,
                    "c0": sl[1].start, "c1": sl[1].stop - 1, "cc": sl[1].start + (sl[1].stop - 1 - sl[1].start) / 2,
                    "len": sl[1].stop - sl[1].start, "r0": sl[0].start, "r1": sl[0].stop - 1})
    return out, k


def read_mean_lines(img, yax, min_len, ncat=None, ink=100, box=None, stem_px=6, x_values=None, gap=6):
    """Mean (or median) lines with their error-bar caps, one per category: a mean line is
    a line that a vertical stem crosses at its centre (black above and below); walking the
    stem up and down (bridging gaps of up to `gap` px) leads to the caps, the lines at its
    ends.  Brackets of significance tests have no stem at their centre and are left out."""
    lines, k = hlines(img, min_len, ink=ink, box=box)
    H = k.shape[0]

    def blk(r, c):
        return 0 <= r < H and k[r, c - 2:c + 3].any()

    def walk(L, step):
        c = int(round(L["cc"]))
        r = L["r0"] - 1 if step < 0 else L["r1"] + 1
        if not all(blk(r + step * i, c) for i in range(stem_px)):
            return None
        last, miss = r, 0
        while 0 <= r < H and miss <= gap:
            if blk(r, c):
                last, miss = r, 0
            else:
                miss += 1
            r += step
        return last

    def cap_at(end, c):
        cands = [L for L in lines if L["c0"] <= c <= L["c1"] and L["r0"] - 3 <= end <= L["r1"] + 3]
        return min(cands, key=lambda L: abs(L["row"] - end)) if cands else None

    means = []
    for L in lines:
        up, dn = walk(L, -1), walk(L, +1)
        if up is None or dn is None:
            continue
        c = int(round(L["cc"]))
        t, b = cap_at(up, c), cap_at(dn, c)
        if t is None or b is None or t is L or b is L:
            continue
        means.append((L, t, b))
    means.sort(key=lambda q: q[0]["cc"])
    if ncat is not None and len(means) != ncat:
        raise dg.CalibrationError(f"found {len(means)} categories, expected {ncat}: "
                                  f"{[round(q[0]['cc']) for q in means]}")
    out = []
    mf = misfit(yax)
    for i, (m, t, b) in enumerate(means):
        y, lo, hi = interval(yax, m["row"], m["thick"] / 2 + mf)
        x = (i + 1) if x_values is None else float(x_values[i])
        rd = {"x": x, "y": y, "lo": lo, "hi": hi, "px": [m["cc"], m["row"]],
              "note": f"line {m['len']} px wide, {m['thick']} px thick; caps at rows {t['row']:.1f} and {b['row']:.1f}"}
        rd["bar_hi"], rd["bar_lo"] = yax.to_value(t["row"]), yax.to_value(b["row"])
        rd["bar_hi_outer"] = yax.to_value(t["row"] - t["thick"] / 2 - mf)
        rd["bar_lo_outer"] = yax.to_value(b["row"] + b["thick"] / 2 + mf)
        rd["px_lo"], rd["px_hi"] = t["row"], b["row"]
        out.append(rd)
    return out


def read_flat_lines(img, yax, min_len, max_len, ncat=None, ink=100, box=None, rgb=None, tol=60, pick=None, x_values=None):
    """Short mean lines without whiskers (black, or of colour `rgb`), one per category,
    numbered from the left; lines longer than max_len (axes) or with vertical black ends
    (brackets of significance tests) are left out.  `pick` (start, step) keeps every
    step-th line from the start-th, for two series drawn side by side."""
    if rgb is None:
        lines, _ = hlines(img, min_len, ink=ink, box=box)
    else:
        m = dg.color_mask(img, rgb, tol)
        fake = np.where(m[..., None], 0, 255).astype(np.uint8).repeat(3, axis=2)
        lines, _ = hlines(fake, min_len, ink=128, box=box)
    lines = [L for L in lines if L["len"] <= max_len]
    # brackets of significance tests: black vertical ends; a mean line has none
    kk = gray(img) < ink

    def has_end_ticks(L):
        for c in (L["c0"], L["c1"]):
            for rr in (range(L["r0"] - 12, L["r0"] - 2), range(L["r1"] + 3, L["r1"] + 13)):
                rr = [r for r in rr if 0 <= r < kk.shape[0]]
                if rr and all(kk[r, max(0, c - 3):c + 4].any() for r in rr):
                    return True
        return False
    spine = left_ticks(img, ink=ink)[1]   # tick labels left of the y spine are not data
    lines = [L for L in lines if not has_end_ticks(L) and L["c0"] > spine]
    lines.sort(key=lambda L: L["cc"])
    if pick is not None:
        lines = lines[pick[0]::pick[1]]
    if ncat is not None and len(lines) != ncat:
        raise dg.CalibrationError(f"found {len(lines)} lines, expected {ncat}: {[round(L['cc']) for L in lines]}")
    mf = misfit(yax)
    out = []
    for i, L in enumerate(lines):
        y, lo, hi = interval(yax, L["row"], L["thick"] / 2 + mf)
        out.append({"x": (i + 1) if x_values is None else float(x_values[i]), "y": y, "lo": lo, "hi": hi, "px": [L["cc"], L["row"]],
                    "note": f"line {L['len']} px wide, {L['thick']} px thick"})
    return out


def read_colour_markers(img, xlabels, ylabels, rgb, tol=60, open_r=6, smin=10, smax=80, xscale="linear",
                        yscale="linear", raster=True, legend_box=None, x_from_ticks=None):
    """Small markers of one colour (filled or open).  With `x_from_ticks` (a list of the
    category values at the labelled x ticks, left to right) x is calibrated on those."""
    fa, xax, yax = calibrate(img, xlabels, ylabels, xscale, yscale, raster=raster)
    m = dg._restrict(dg.color_mask(img, rgb, tol), fa.box, inset=3)
    m = ndi.binary_fill_holes(m)
    yy, xx = np.mgrid[-open_r:open_r + 1, -open_r:open_r + 1]
    m = ndi.binary_opening(m, structure=(xx ** 2 + yy ** 2) <= open_r ** 2)
    lab, _ = ndi.label(m)
    out = []
    b0, b1, b2, b3 = fa.box
    for i, sl in enumerate(ndi.find_objects(lab)):
        h, w = sl[0].stop - sl[0].start, sl[1].stop - sl[1].start
        if not (smin <= h <= smax and smin <= w <= smax and abs(h - w) <= 0.3 * max(h, w)):
            continue   # a marker is about as tall as wide (letters that survive the opening are not)
        rr, cc = np.nonzero(lab[sl] == i + 1)
        r, c = sl[0].start + rr.mean(), sl[1].start + cc.mean()
        if legend_box is not None:
            lx0, ly0, lx1, ly1 = legend_box
            if b0 + lx0 * (b2 - b0) <= c <= b0 + lx1 * (b2 - b0) and b1 + ly0 * (b3 - b1) <= r <= b1 + ly1 * (b3 - b1):
                continue
        y, lo, hi = interval(yax, r, h / 4 + misfit(yax))
        out.append({"x": xax.to_value(c) if xax is not None else float(c), "y": y, "lo": lo, "hi": hi,
                    "px": [float(c), float(r)], "note": f"marker blob {w}x{h} px"})
    out.sort(key=lambda q: q["x"])
    if xax is None:   # categorical: numbered 1, 2, ... from the left
        for i, q in enumerate(out):
            q["x"] = i + 1
    return out


def read_bars(img, ylabels, min_len, ink=110, whiskers=False, x_values=None, which="all", by_ticks=False):
    """Outlined bars on a raster figure, numbered from the left."""
    fa = raster_axes(img, ink=ink + 20)
    yax = y_axis_left(img, ylabels, which=which, ink=ink + 20)
    base = fa.box[3]
    lines, k = hlines(img, min_len, ink=ink)

    def down(c, r):
        n, rr = 0, r
        while rr < k.shape[0] and k[rr, max(0, c - 2):c + 3].any():
            rr += 1
            n += 1
        return rr

    bars = []
    for L in lines:
        if L["row"] > base - 15 or L["thick"] < 4:
            continue   # the baseline, or the bottom edges of points sitting on a bar
        ends = [down(L["c0"] + 2, L["r1"] + 1), down(L["c1"] - 2, L["r1"] + 1)]
        if all(abs(e - base) <= 12 for e in ends):
            bars.append(L)
    bars.sort(key=lambda L: L["cc"])
    out = []
    mf = misfit(yax)
    for i, L in enumerate(bars):
        y, lo, hi = interval(yax, L["row"], L["thick"] / 2 + mf)
        x = (i + 1) if x_values is None else float(x_values[i])
        if by_ticks:   # the category is the x tick under the bar (a bar not found leaves a gap)
            xt = sorted(fa.x_ticks)
            x = 1 + min(range(len(xt)), key=lambda j: abs(xt[j] - L["cc"]))
        rd = {"x": x, "y": y, "lo": lo, "hi": hi, "px": [L["cc"], L["row"]],
              "note": f"bar top {L['len']} px wide, {L['thick']} px thick"}
        if whiskers:
            c = int(round(L["cc"]))
            r = L["r0"] - 1
            top = None
            while r > 0 and k[r, c - 2:c + 3].any():
                top = r
                r -= 1
            if top is not None and L["r0"] - top > 6:
                y_hi = yax.to_value(top + 2)
                rd["bar_hi"] = y_hi
                rd["bar_lo"] = 2 * y - y_hi
                rd["bar_hi_outer"] = yax.to_value(top - mf)
                rd["bar_lo_outer"] = 2 * y - rd["bar_hi_outer"]
                rd["px_lo"] = top
                rd["note"] += "; upper whisker to row %d, lower taken as its mirror (hidden in the bar)" % top
            else:
                rd["note"] += "; no whisker above the bar"
        out.append(rd)
    return out


def read_boxes(img, yax, min_len, ink=100, pick=None, x_values=None):
    """Medians of box plots, with the whisker ends (minimum and maximum) as the range."""
    lines, _ = hlines(img, min_len, ink=ink)
    spine = left_ticks(img, ink=ink)[1]
    lines = [L for L in lines if L["c0"] > spine + 3]
    lines.sort(key=lambda L: L["cc"])
    groups = []
    for L in lines:
        if groups and abs(L["cc"] - groups[-1][0]["cc"]) <= min_len / 2:
            groups[-1].append(L)
        else:
            groups.append([L])
    boxes = []
    for g in groups:
        w = max(L["len"] for L in g)
        full = sorted([L for L in g if L["len"] >= 0.85 * w], key=lambda L: L["row"])
        if len(full) != 3:
            continue
        caps = sorted([L for L in g if L["len"] < 0.7 * w], key=lambda L: L["row"])
        boxes.append((full, caps))
    if pick is not None:
        boxes = boxes[pick[0]::pick[1]]
    mf = misfit(yax)
    out = []
    for i, (full, caps) in enumerate(boxes):
        m = full[1]
        y, lo, hi = interval(yax, m["row"], m["thick"] / 2 + mf)
        rd = {"x": (i + 1) if x_values is None else float(x_values[i]), "y": y, "lo": lo, "hi": hi,
              "px": [m["cc"], m["row"]], "note": f"median line {m['len']} px wide; box edges at rows {full[0]['row']:.0f}, {full[2]['row']:.0f}"}
        if len(caps) >= 2:
            t, b = caps[0], caps[-1]
            rd["bar_hi"], rd["bar_lo"] = yax.to_value(t["row"]), yax.to_value(b["row"])
            rd["bar_hi_outer"] = yax.to_value(t["row"] - t["thick"] / 2 - mf)
            rd["bar_lo_outer"] = yax.to_value(b["row"] + b["thick"] / 2 + mf)
            rd["px_lo"], rd["px_hi"] = t["row"], b["row"]
            rd["note"] += "; whisker caps (minimum, maximum) read as the range"
        out.append(rd)
    return out
