"""Scatter points and curves of adebowale2021 (second figure pass).

axes      both axes from their tick marks outside the spines.  The y ticks are
          `_violin.left_ticks`; the x ticks are runs hanging below the x spine's
          lower edge (the median edge over the box columns).  The longest ticks
          (at least 80% of the longest; minor ticks of a log axis are shorter) are
          matched in order to the printed labels the reading file gives, the only
          values typed in from the paper.  On a log axis with three or more labels
          whose longest ticks are exactly the labelled, evenly spaced decades,
          those are used.  Otherwise on a log axis every tick is used
          when there are four or more (`log_axis_anchored`: the decade length
          under which most ticks, majors and minors, sit on 1-9 x 10^k positions,
          counted from the box corner, which carries the first printed label; in
          a raster majors and minors cannot be told apart by length).
          Otherwise, when find_axes already finds as many
          labelled ticks as labels (thin vector spines), those are used.  Linear or
          log10 fit; its misfit (at least half a pixel) enters every interval.
points    markers of one colour: the colour mask inside the box (holes of open
          markers filled; an opening of `open_px` removes thinner lines of the
          same colour, such as fit lines); each connected blob whose area is
          0.4-1.8 times the median blob area is one marker, at its centroid.
          Blobs of other sizes are overlapping or clipped markers and are left
          out, as are blobs whose height and width differ by more than a third
          (markers partly hidden behind another series, or clipped); a blob
          with dark text just to its right is a legend entry and is left out, as
          are blobs inside `exclude` (crop-pixel boxes, for legends whose text is
          drawn in the marker's colour).  Interval: a quarter of the marker size
          plus the misfit.  With `bars`, the vertical error bar of the marker's
          colour (the unopened mask) is followed up and down from the marker; its
          ends, less half the cap thickness, are the bar ends.
curve     a curve drawn as overlapping markers or a thick line of one colour: at
          each requested x, the colour-mask rows in a +-3 px column band; the
          value is their middle and the interval their half-extent plus misfit.
"""
import math
import os
import sys

import numpy as np
from scipy import ndimage as ndi

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _common as C  # noqa: E402
import _violin as V  # noqa: E402
from boxgraph import digitize as dg  # noqa: E402


def bottom_ticks(img, fa, max_len=160):
    d = C.dark_mask(img, level=120)
    c0, c1, r1 = int(fa.box[0]), int(fa.box[2]), int(round(fa.box[3]))
    edges = []
    for c in range(c0 + 5, c1 - 5):
        r = r1
        while r < d.shape[0] - 1 and d[r, c] and r - r1 < 60:
            r += 1
        edges.append(r)
    edge = int(np.median(edges))
    lens = {}
    for c in range(max(0, c0 - 8), min(d.shape[1], c1 + 8)):
        n = 0
        while n < max_len and edge + n < d.shape[0] and d[edge + n, c]:
            n += 1
        if 3 <= n < max_len:
            lens[c] = n
    groups = dg._runs(np.array(sorted(lens))) if lens else []
    return [((s + e + 1) / 2, max(lens[c] for c in range(s, e + 1))) for s, e in groups if e - s + 1 <= 60]


def _major(ticks, n_labels, what, frac=0.8):
    if not ticks:
        raise dg.CalibrationError(f"no {what} tick marks")
    longest = max(n for _, n in ticks)
    major = sorted(p for p, n in ticks if n >= frac * longest)
    if len(major) != n_labels:
        raise dg.CalibrationError(f"found {len(major)} labelled {what} ticks, expected {n_labels}: {major}")
    return major


def log_axis_anchored(ticks, anchor_px, anchor_val, sign, span, ndec, tol=4.0):
    """A log10 axis from every tick mark (majors and 2-9 minors), anchored at the
    box corner, which carries the first printed label (`anchor_val`).  A grid
    search over the decade length D: the placement under which most ticks lie
    within `tol` px of a 1-9 x 10^k position wins (ties: the smaller summed
    distance).  D is searched between span/(ndec + 1) and span/max(ndec - 1, 0.5),
    where `span` is the box length along the axis and `ndec` the decades between
    the first and last printed labels (the last label lies inside the box).  The
    matched ticks with their values are the calibration marks; the anchor itself
    is not a mark."""
    pos = np.array(sorted(p for p, _ in ticks), float)
    a0 = math.log10(float(anchor_val))
    lm = np.log10(np.arange(1, 11))
    best = None
    for D in np.arange(span / (ndec + 1), span / max(ndec - 1, 0.5), 0.5):
        u = a0 + sign * (pos - anchor_px) / D
        k = np.floor(u)
        f = u - k
        dist = np.abs(f[:, None] - lm[None, :]) * D
        j = dist.argmin(axis=1)
        d = dist[np.arange(len(pos)), j]
        ok = d <= tol
        score = (int(ok.sum()), -float(d[ok].sum()))
        if best is None or score > best[0]:
            vals = 10 ** (k + lm[j])
            best = (score, [(float(pos[i]), float(vals[i])) for i in range(len(pos)) if ok[i]])
    marks = best[1]
    if len(marks) < 4:
        raise dg.CalibrationError(f"only {len(marks)} ticks matched an anchored log scale")
    return dg.Axis("log10", marks)


def _one_axis(fa_ticks, all_ticks, labels, scale, frac, what, anchor):
    """labels in pixel order (top to bottom for y, left to right for x); `anchor`
    (pixel, value, sign) is the box corner and the label printed there."""
    if scale == "log10" and len(labels) >= 3 and all_ticks:
        # the labelled decades drawn as the longest ticks, evenly spaced: use them
        longest = max(n for _, n in all_ticks)
        major = sorted(p for p, n in all_ticks if n >= frac * longest)
        if len(major) == len(labels):
            gaps = np.diff(major)
            if gaps.max() - gaps.min() <= 0.02 * gaps.mean() + 2:
                return dg.Axis(scale, [(p, float(v)) for p, v in zip(major, labels)])
    if scale == "log10" and len(all_ticks) > len(labels) + 2:      # minor ticks drawn
        try:
            ndec = round(abs(math.log10(float(labels[-1]) / float(labels[0]))))
            return log_axis_anchored(all_ticks, *anchor, ndec=ndec)
        except dg.CalibrationError:
            pass
    if len(fa_ticks) == len(labels):
        return dg.Axis(scale, [(p, float(v)) for p, v in zip(sorted(fa_ticks), labels)])
    major = _major(all_ticks, len(labels), what, frac)
    return dg.Axis(scale, [(p, float(v)) for p, v in zip(major, labels)])


def axes(img, xlabels, ylabels, xscale="linear", yscale="linear", frac=0.8):
    """`xlabels` left to right, `ylabels` top to bottom (printed values)."""
    fa = dg.find_axes(img)
    yax = _one_axis(fa.y_ticks, V.left_ticks(img, fa), ylabels, yscale, frac, "y",
                    (fa.box[3], ylabels[-1], -1, fa.box[3] - fa.box[1]))
    xax = _one_axis(fa.x_ticks, bottom_ticks(img, fa), xlabels, xscale, frac, "x",
                    (fa.box[0], xlabels[0], 1, fa.box[2] - fa.box[0]))
    return fa, xax, yax


def _x_err(xax, col, half):
    a, b = xax.to_value(col - half), xax.to_value(col + half)
    return min(a, b), max(a, b)


def points(img, color, xlabels, ylabels, xscale="linear", yscale="linear", tol=80, open_px=0,
           fill=True, exclude=(), bars=False, min_area=60):
    fa, xax, yax = axes(img, xlabels, ylabels, xscale, yscale)
    raw = dg._restrict(dg.color_mask(img, color, tol), fa.box, inset=3)
    m = ndi.binary_fill_holes(raw) if fill else raw.copy()
    if open_px:
        k = 2 * open_px + 1
        m = ndi.binary_opening(m, structure=np.ones((k, k), bool))
    lab, n = ndi.label(m)
    objs = ndi.find_objects(lab)
    areas = ndi.sum(m, lab, range(1, n + 1)) if n else []
    blobs = [(i, sl, a) for i, (sl, a) in enumerate(zip(objs, areas)) if a >= min_area]
    if not blobs:
        return []
    med = float(np.median([a for _, _, a in blobs]))
    dk = C.dark_mask(img)
    out = []
    for i, sl, a in blobs:
        h, w = sl[0].stop - sl[0].start, sl[1].stop - sl[1].start
        rc, cc = ndi.center_of_mass(lab[sl] == i + 1)
        rc += sl[0].start + 0.5
        cc += sl[1].start + 0.5
        if any(x0 <= cc <= x1 and y0 <= rc <= y1 for x0, y0, x1, y1 in exclude):
            continue
        win = dk[max(0, int(rc - h)):int(rc + h), int(cc + w):int(cc + 5 * w)]
        if win.sum() > 0.4 * h * w:
            continue                                   # legend entry
        x = xax.to_value(cc)
        if not 0.4 * med <= a <= 1.8 * med:
            continue      # overlapping markers (a blob of another size): left out, see figures.md
        if not 0.75 <= h / w <= 1.33:
            continue      # a marker partly hidden behind another series or clipped by a spine
        size = max(h, w)
        y, lo, hi = C._interval(yax, rc, 0.25 * size + C._misfit(yax))
        xlo, xhi = _x_err(xax, cc, 0.25 * size + C._misfit(xax))
        rd = {"x": x, "y": y, "lo": lo, "hi": hi, "px": [float(cc), float(rc)],
              "note": f"marker {w}x{h} px; x {xlo:.4g}-{xhi:.4g}; misfit x {xax.residual_px:.2f}, y {yax.residual_px:.2f} px"}
        if bars:
            col = int(round(cc))
            band = raw[:, col - 2:col + 3].any(axis=1)
            top, bot = int(sl[0].start), int(sl[0].stop) - 1
            r = top
            while r > 0 and band[r - 1]:
                r -= 1
            rt = r
            r = bot
            while r < len(band) - 1 and band[r + 1]:
                r += 1
            rb = r
            if rt < top - 3 and rb > bot + 3:
                cap = 4.0
                rd["bar_hi"], rd["bar_lo"] = yax.to_value(rt + cap / 2), yax.to_value(rb - cap / 2)
                rd["bar_hi_outer"] = yax.to_value(rt - C._misfit(yax))
                rd["bar_lo_outer"] = yax.to_value(rb + C._misfit(yax))
                rd["px_lo"], rd["px_hi"] = float(rt), float(rb)
                rd["note"] += f"; error bar rows {rt}-{rb}"
            else:
                rd["bar_hi"], rd["bar_lo"] = hi, lo
                rd["bar_hi_outer"], rd["bar_lo_outer"] = hi, lo
                rd["note"] += "; error bar hidden in the marker"
        out.append(rd)
    out.sort(key=lambda r: r["x"])
    return out


def curve(img, color, xlabels, ylabels, at, xscale="linear", yscale="linear", tol=80):
    fa, xax, yax = axes(img, xlabels, ylabels, xscale, yscale)
    m = dg._restrict(dg.color_mask(img, color, tol), fa.box, inset=3)
    out = []
    for x in at:
        col = xax.to_pixel(x)
        c = int(round(col))
        rows = np.nonzero(m[:, max(0, c - 3):c + 4].any(axis=1))[0]
        if len(rows) == 0:
            out.append({"x": x, "y": None, "note": "no curve pixels at this x"})
            continue
        runs = dg._runs(rows)
        if len(runs) > 1:
            # keep the run nearest the others' middle: several runs are markers of one
            # curve when they lie within 25 px of each other
            gaps = [runs[i + 1][0] - runs[i][1] for i in range(len(runs) - 1)]
            if max(gaps) > 25:
                out.append({"x": x, "y": None, "note": f"curve pixels in separate runs {runs}"})
                continue
        r0, r1 = rows.min(), rows.max()
        rc = (r0 + r1 + 1) / 2
        y, lo, hi = C._interval(yax, rc, (r1 - r0 + 1) / 2 + C._misfit(yax))
        out.append({"x": x, "y": y, "lo": lo, "hi": hi, "px": [float(col), float(rc)],
                    "px_lo": float(r0), "px_hi": float(r1 + 1),
                    "note": f"curve rows {r0}-{r1} in columns {c - 3}-{c + 3}; misfit y {yax.residual_px:.2f} px"})
    return out
