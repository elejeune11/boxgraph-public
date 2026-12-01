"""Marker reading for the scatter/line panels of nam2016 (Figs. 2, 3, 5, S1B), written for this pass.
Everything comes from the rendered crop:

- y axis: the longest vertical run of dark ink is the y-axis line; its tick marks are the short
  horizontal runs of dark ink just left of it (sampled in a column `tick_off` px left of the line,
  between the tick labels and the axis). The printed labels are matched to the ticks bottom to top
  and a straight line is fitted; its largest residual is the calibration misfit.
- x axis: the x-axis line lies at the row of the lowest y tick (the 0.0 tick: the axes cross there).
  The x tick marks hang below it; they are found as runs of dark ink in a row `xdepth` px below the
  axis, dark for 10 px above and below that row (for a log axis a row only the long major ticks
  reach). Coloured markers on the axis are not dark ink, so they do not hide a tick there. The y-axis line continues below the x
  axis as the first tick. Labels are matched left to right; linear or log10 fit, misfit as for y.
  The axis line is found from the ticks, so markers and data lines drawn over it do not matter.
- markers: pixels near the series colour, holes filled, opened with a square `open_px` wide so the
  thin connecting lines and error bars vanish; the remaining blobs are markers. The full marker size
  is taken from the series' legend marker (or the median blob). A marker partly covered by a marker of
  another series (drawn on top, colours `cover`) comes out short on the covered side: its centre is
  put half a full marker from the edge that is seen, and the interval is widened by 3 px. A marker
  seen over less than 40% of both its height and width, or less than 30% of either, is not read.
  With `cover`, markers are found as blobs of (this colour | cover colour) and the extent of this
  colour's ink inside each is the part of the marker seen (the corners of a square under a circle
  give its full extent).
- error bars (optional): the stem of the series colour above and below the marker, in a band of
  columns at the marker centre; its far ends are the bar ends. An end hidden inside the marker is
  reported at the marker's edge (the bar is at most the marker).
"""

from __future__ import annotations

import numpy as np
from scipy import ndimage as ndi

import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("_kit", Path(__file__).with_name("_kit.py"))
K = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(K)


def calibrate(img, xvals, yvals, xlog=False, tick_off=25, xdepth=30, ink_thr=120.0, ycol=None):
    ink = K.dark(img, ink_thr)
    H, W = ink.shape
    if ycol is None:
        # the y-axis line: the column with the longest vertical run of ink of any colour (a coloured
        # trace drawn along the axis hides the black) among those with some black visible (the
        # axis above or below the trace; a coloured jump in a trace has none)
        nonpaper = img.astype(float).mean(axis=2) <= 200
        runl = np.array([K.longest_run(nonpaper[:, c])[0] for c in range(W)])
        darkl = np.array([K.longest_run(ink[:, c])[0] for c in range(W)])
        ok = darkl >= 30
        score = np.where(ok, runl, 0)
        n0 = int(score.max())
        best = (n0, int(np.argmax(score)))
        cols = [c for c in range(W) if score[c] >= 0.9 * n0]
        grp = [g for g in K.runs(cols) if g[0] <= best[1] <= g[1]][0]
    else:
        grp = ycol
    yc0, yc1 = grp
    # the y-axis line may be broken where a marker is drawn over it: its extent is that of all
    # long runs of ink in its column
    # (a coloured line drawn along the axis, e.g. a creep trace's jump at t = 0, hides the black line:
    # its extent is followed on any ink, coloured or not)
    paper = img.astype(float).mean(axis=2) > 200
    allr = K.runs(np.nonzero(~paper[:, (yc0 + yc1) // 2])[0])
    first = [g for g in allr if g[1] - g[0] >= 50][0]
    ya, yb = first
    for g in allr:
        if g[0] > yb and g[0] - yb <= 200 and g[1] - g[0] >= 4:
            yb = g[1]
    c = yc0 - tick_off
    rows = np.nonzero(ink[max(ya - 10, 0):yb + 10, c])[0] + max(ya - 10, 0)
    yt = [((a + b) / 2.0) for a, b in K.runs(rows) if 3 <= b - a + 1 <= 40]
    # a tick runs unbroken from the sample column to the axis line (a label digit does not)
    # (a marker drawn over the root of a tick is ink too: any pixel darker than the paper counts)
    yt =[r for r in yt if not paper[int(round(r)), c:yc0].any()]
    yt = sorted(yt, reverse=True)
    if len(yt) != len(yvals):
        raise ValueError(f"y ticks {[round(r) for r in yt]} for labels {yvals}")
    yax = K.Axis(yt, yvals, what="y")
    row0 = int(round(yt[0]))
    # the axis line: dark rows around the 0 tick row in the y-axis line's neighbourhood to the right
    r = row0
    while r + 1 < H and ink[r + 1, yc1 + 5:yc1 + 25].all():
        r += 1
    axis_bottom = r
    rr = axis_bottom + xdepth
    cols = np.nonzero(ink[rr, yc0 - 5:])[0] + yc0 - 5
    xt = [((a + b) / 2.0) for a, b in K.runs(cols) if 3 <= b - a + 1 <= 40]
    # a tick is a vertical run of dark ink through that row (markers, being coloured, are not dark;
    # a marker drawn over the root of a tick does not hide this part)
    xt = [x for x in xt if ink[rr - 10:rr + 11, int(round(x))].all()]
    if len(xt) != len(xvals):
        raise ValueError(f"x ticks {[round(x) for x in xt]} for labels {xvals}")
    xax = K.Axis(xt, xvals, log=xlog, what="x")
    return xax, yax, (yc0, yc1), row0


def blobs(mask, open_px):
    m = ndi.binary_fill_holes(mask)
    m = ndi.binary_opening(m, structure=np.ones((open_px, open_px), bool))
    lab, n = ndi.label(m)
    out = []
    for i, sl in enumerate(ndi.find_objects(lab), start=1):
        b = lab[sl] == i
        rr = np.nonzero(b.any(axis=1))[0]
        cc = np.nonzero(b.any(axis=0))[0]
        out.append([sl[1].start + cc.min(), sl[1].start + cc.max(), sl[0].start + rr.min(), sl[0].start + rr.max()])
    return out


def read_at(img, rgb, xvals, yvals, at, xlog=False, tol=70, open_px=21, legend_above=None, error_bars=False,
            tick_off=25, xdepth=30, ink_thr=120.0, band=12, note="", ycol=None, cover=()):
    """Read one series at given x positions, for panels whose markers touch or overlap their
    neighbours (blobs merge) and carry error bars of their own colour.

    The colour mask is opened with a square `open_px` wide: stems, caps and connecting lines vanish,
    marker bodies stay (a little eroded: a triangle loses its apex). At each x, the opened mask in a
    band of columns `band` px either side of the x position gives the body's top and bottom rows (the
    longest run there). The erosion is undone with the series' legend marker, measured both raw (in a
    7 px column band at its centre: the legend line is horizontal, so the column shows the full marker)
    and opened: the same offsets apply to every marker of the series. The marker centre is the middle
    of the restored extent. A body shorter than half the legend marker is not read (hidden or absent).
    Error bars: the stem of the series colour in a 7 px band at the x position, followed from the
    restored marker edges outward over gaps of at most 3 px; an end that does not leave the marker is
    reported at the marker's edge (the bar is at most the marker)."""
    xax, yax, (yc0, yc1), row0 = calibrate(img, xvals, yvals, xlog=xlog, tick_off=tick_off, xdepth=xdepth,
                                           ink_thr=ink_thr, ycol=ycol)
    raw = K.near(img, rgb, tol)
    raw[:, :yc0 - 40] = False
    cov = None
    if cover:
        cov = np.zeros(raw.shape, bool)
        for c in cover:
            cov |= K.near(img, c, tol)
    op = ndi.binary_opening(ndi.binary_fill_holes(raw), structure=np.ones((open_px, open_px), bool))
    leg_row = yax.to_px(legend_above)
    lb = [b for b in blobs(raw, open_px) if (b[2] + b[3]) / 2 < leg_row]
    if not lb:
        raise ValueError("legend marker not found")
    c0, c1, r0, r1 = lb[0]
    lc = int(round((c0 + c1) / 2))
    rr = np.nonzero(raw[:, lc - 3:lc + 4].any(axis=1))[0]
    rr = [g for g in K.runs(rr) if g[0] <= (r0 + r1) / 2 <= g[1]][0]
    d_top, d_bot = r0 - rr[0], rr[1] - r1
    s = rr[1] - rr[0] + 1
    out = []
    for x in at:
        xf = float(x)
        cx = float(xax.to_px(xf))
        ci = int(round(cx))
        col = op[:, ci - band:ci + band + 1].any(axis=1)
        col[:int(leg_row)] = False
        runs = [g for g in K.runs(np.nonzero(col)[0])]
        if not runs:
            out.append({"x": xf, "y": None, "note": "no marker body of this colour at this x"})
            continue
        a, b = max(runs, key=lambda g: g[1] - g[0])
        top, bot = a - d_top, b + d_bot
        how = ""
        if cov is not None and bot - top + 1 < 0.9 * s:
            above = cov[max(a - 8, 0):a, ci - band:ci + band + 1].any()
            below = cov[b + 1:b + 9, ci - band:ci + band + 1].any()
            if above and not below:
                top = bot - (s - 1)
                how = "; top of the marker covered by another series' marker: centre from its bottom edge"
            elif below and not above:
                bot = top + (s - 1)
                how = "; bottom of the marker covered by another series' marker: centre from its top edge"
        if bot - top + 1 < 0.5 * s:
            out.append({"x": xf, "y": None, "note": f"marker body only {bot - top + 1} px tall (full {s}): hidden"})
            continue
        if how:
            how += " (+3 px)"
        if bot - top + 1 > 1.25 * s:
            # two markers of this series stacked in the band: not expected; take the middle, widen
            how = f"; body {bot - top + 1} px tall against {s}: interval widened"
        row = (top + bot) / 2.0
        ext = max(0.0, (bot - top + 1 - s) / 2.0)
        prec = 2.0 + yax.misfit + ext + (3.0 if how.startswith("; top") or how.startswith("; bottom") else 0.0)
        y = float(yax.to_val(row))
        lo, hi = sorted([float(yax.to_val(row + prec)), float(yax.to_val(row - prec))])
        # where the body is in x: the middle of the opened body's columns in its middle row
        mr = int(round((a + b) / 2))
        cc = [g for g in K.runs(np.nonzero(op[mr, :])[0]) if g[0] - band - 2 <= ci <= g[1] + band + 2]
        xs = ""
        if cc:
            g = cc[0]
            if g[1] - g[0] + 1 <= 1.3 * s:
                bc = (g[0] + g[1]) / 2.0
                if abs(bc - cx) > s / 4.0:
                    out.append({"x": xf, "y": None, "note": f"no marker centred at this x: the body here is centred "
                                                            f"at x = {float(xax.to_val(bc)):.3g} (a neighbour)"})
                    continue
                xs = f"; body centred at x = {float(xax.to_val(bc)):.3g}"
            else:
                xs = "; body merged with a neighbour's in x"
        d = {"x": xf, "y": y, "lo": lo, "hi": hi, "px": [cx, row], "px_lo": row + prec, "px_hi": row - prec,
             "note": f"marker body rows {top}-{bot} (legend marker {s} px); y misfit {yax.misfit:.1f} px, "
                     f"x misfit {xax.misfit:.1f} px" + xs + how + (f"; {note}" if note else "")}
        if error_bars:
            st = raw[:, ci - 3:ci + 4].any(axis=1)
            H = len(st)
            t = top
            while t > 0 and st[max(t - 4, 0):t].any():
                t -= 1
            bb = bot
            while bb + 1 < H and st[bb + 1:bb + 5].any() and bb + 1 < row0 + 3:
                bb += 1
            hid = []
            if t >= top:
                t = top
                hid.append("upper end inside the marker")
            else:
                # the end is the middle of the cap line (the rows where the ink is wide)
                k = t
                while k < top and raw[k, ci - 20:ci + 21].sum() > 15:
                    k += 1
                t = (t + k - 1) / 2.0 if k > t else t
            if bb <= bot:
                bb = bot
                hid.append("lower end inside the marker")
            else:
                k = bb
                while k > bot and raw[k, ci - 20:ci + 21].sum() > 15:
                    k -= 1
                bb = (bb + k + 1) / 2.0 if k < bb else bb
            p = 3.0 + yax.misfit
            d.update({"bar_lo": float(yax.to_val(bb)), "bar_hi": float(yax.to_val(t)),
                      "bar_lo_outer": float(yax.to_val(bb + p)), "bar_hi_outer": float(yax.to_val(t - p)),
                      "px_lo": bb + p, "px_hi": t - p})
            d["note"] += f"; error bar rows {t}-{bb}" + (f" ({', '.join(hid)})" if hid else "")
        out.append(d)
    return out


def read_bar_group(img, group, series, xvals, yvals, tol=70, tick_off=25, xdepth=30, ink_thr=120.0):
    """A grouped bar chart: the bars standing on the x axis next to category tick `group` (1-based,
    left to right). series: [(rgb, x value to report)], the bar colours as in the legend.
    Axes as in calibrate (the category ticks are matched to 1, 2, ...). A bar is a blob of its colour
    whose bottom lies on the x axis (legend swatches do not) and whose centre is nearest the group's
    tick; its value is the top edge: in the middle half of its columns, the first row of its colour
    (median over the columns). Interval: 2 px plus the y misfit, plus the spread of the top edge."""
    xax, yax, (yc0, yc1), row0 = calibrate(img, xvals, yvals, tick_off=tick_off, xdepth=xdepth, ink_thr=ink_thr)
    cx = float(xax.to_px(group))
    half = abs(float(xax.to_px(2)) - float(xax.to_px(1))) / 2.0
    out = []
    for rgb, xval in series:
        m = K.near(img, rgb, tol)
        lab, n = ndi.label(m)
        best = None
        for i, sl in enumerate(ndi.find_objects(lab), start=1):
            r0, r1, c0, c1 = sl[0].start, sl[0].stop - 1, sl[1].start, sl[1].stop - 1
            if abs(r1 - row0) > 12 or c1 - c0 < 20:
                continue
            cc = (c0 + c1) / 2.0
            if abs(cc - cx) < half and (best is None or abs(cc - cx) < abs(best[0] - cx)):
                best = (cc, c0, c1, i)
        if best is None:
            out.append({"x": xval, "y": None, "note": "no bar of this colour on the axis in this group"})
            continue
        cc, c0, c1, i = best
        w = c1 - c0 + 1
        tops = []
        for c in range(int(c0 + w / 4), int(c1 - w / 4) + 1):
            rows = np.nonzero(lab[:, c] == i)[0]
            tops.append(rows.min())
        top = float(np.median(tops))
        spread = float(np.max(tops) - np.min(tops))
        prec = 2.0 + yax.misfit + spread
        y = float(yax.to_val(top))
        lo, hi = sorted([float(yax.to_val(top + prec)), float(yax.to_val(top - prec))])
        out.append({"x": xval, "y": y, "lo": lo, "hi": hi, "px": [cc, top], "px_lo": top + prec, "px_hi": top - prec,
                    "note": f"bar columns {c0}-{c1}, top edge row {top:.0f} (spread {spread:.0f} px); "
                            f"y misfit {yax.misfit:.1f} px"})
    return out


def read_curve(img, rgb, xvals, yvals, at, segments, tol=70, tick_off=25, xdepth=30, ink_thr=120.0,
               max_jump=25, ylog=False, note=""):
    """A curve of one colour, read at x positions `at`. A creep-recovery trace jumps vertically where
    the stress is applied and removed; it is traced in `segments`, each (x_from, x_to, x_seed) in x
    units: from the seed column (where the longest run of the colour is taken as the curve) the trace
    goes column by column both ways within the segment, keeping the run nearest the previous centre
    (_kit.trace). Values are read as in _kit.read_traced: the middle of the line's ink, the interval
    its half-width plus the calibration misfits plus 1 px. A position outside every segment, or where
    the line is hidden (another colour drawn over it), is not read."""
    xax, yax, (yc0, yc1), row0 = calibrate(img, xvals, yvals, tick_off=tick_off, xdepth=xdepth, ink_thr=ink_thr)
    mask = K.near(img, rgb, tol)
    mask[:, :yc1 + 3] = False
    W = mask.shape[1]
    cent = np.full(W, np.nan)
    half = np.full(W, np.nan)
    seg_cols = []
    for x0, x1, xs in segments:
        c0, c1 = int(np.ceil(xax.to_px(x0))), int(np.floor(xax.to_px(x1)))
        c0, c1 = max(c0, yc1 + 3), min(c1, W - 1)
        cs = int(round(xax.to_px(xs)))
        rr = [g for g in K.runs(np.nonzero(mask[:, cs])[0]) if g[1] - g[0] >= 2]
        if not rr:
            continue
        a, b = max(rr, key=lambda g: g[1] - g[0])
        seed = (a + b) / 2.0
        cr, hr = K.trace(mask, cs, c1, seed_row=seed, max_jump=max_jump)
        cl, hl = K.trace(mask, cs, c0, seed_row=seed, max_jump=max_jump)
        sl = slice(c0, c1 + 1)
        cent[sl] = np.where(np.isfinite(cr[sl]), cr[sl], cl[sl])
        half[sl] = np.where(np.isfinite(hr[sl]), hr[sl], hl[sl])
        seg_cols.append((c0, c1))
    out = []
    for x in at:
        c = float(xax.to_px(float(x)))
        if not any(c0 + 3 <= c <= c1 - 3 for c0, c1 in seg_cols):
            out.append({"x": float(x), "y": None, "note": "outside the traced segments"})
            continue
        r = K.read_traced(cent, half, xax, yax, [float(x)], note=note)[0]
        out.append(r)
    return out


def read_series(img, rgb, xvals, yvals, at=(), xlog=False, tol=70, open_px=21, cover=(), legend_above=None,
                legend_right=None, ref_size=None, error_bars=False, snap=None, tick_off=25, xdepth=30,
                min_frac=0.4, ink_thr=120.0, note=""):
    """legend_above: y value above which blobs are legend markers; legend_right: x pixel fraction of
    the width right of which blobs above legend_above... (blobs with value > legend_above are legend)."""
    xax, yax, (yc0, yc1), row0 = calibrate(img, xvals, yvals, xlog=xlog, tick_off=tick_off, xdepth=xdepth,
                                           ink_thr=ink_thr)
    m = K.near(img, rgb, tol)
    m[:, :yc0 - 40] = False
    cov = np.zeros(m.shape, bool)
    for c in cover:
        cov |= K.near(img, c, tol)
    bl = blobs(m, open_px)
    if cover:
        # a marker drawn under another series' marker: the blobs of (this colour | cover colour);
        # in each, the extent of this colour's ink (lightly opened so stray edge pixels go) is the
        # part of the marker that is seen
        cov_m = cov.copy()
        cov_m[:, :yc0 - 40] = False
        mo = ndi.binary_opening(m, structure=np.ones((5, 5), bool))
        bl = []
        for c0, c1, r0, r1 in blobs(m | cov_m, open_px):
            sub = mo[r0:r1 + 1, c0:c1 + 1]
            if sub.sum() < 60:
                continue
            rr = np.nonzero(sub.any(axis=1))[0]
            cc = np.nonzero(sub.any(axis=0))[0]
            bl.append([c0 + cc.min(), c0 + cc.max(), r0 + rr.min(), r0 + rr.max()])
    leg_row = yax.to_px(legend_above) if legend_above is not None else -1
    legend = [b for b in bl if (b[2] + b[3]) / 2 < leg_row]
    data = [b for b in bl if (b[2] + b[3]) / 2 >= leg_row]
    if ref_size is not None:
        s = float(ref_size)
    elif legend:
        b = legend[0]
        s = float(max(b[1] - b[0], b[3] - b[2]) + 1)
    else:
        s = float(np.median([max(b[1] - b[0], b[3] - b[2]) + 1 for b in data])) if data else 0
    found = []
    for c0, c1, r0, r1 in sorted(data, key=lambda b: b[0]):
        w, h = c1 - c0 + 1, r1 - r0 + 1
        if w < min_frac * s and h < min_frac * s:
            continue
        extra, how = 0.0, []

        def centre(a0, a1, n, axis_hits):
            # axis_hits(lo_side, hi_side): is the cover ink just beyond each edge?
            if n >= 0.9 * s:
                return (a0 + a1) / 2.0, 0.0, ""
            lo_cov, hi_cov = axis_hits
            if lo_cov and not hi_cov:
                return a1 - (s - 1) / 2.0, 3.0, "low side covered"
            if hi_cov and not lo_cov:
                return a0 + (s - 1) / 2.0, 3.0, "high side covered"
            return (a0 + a1) / 2.0, (s - n) / 2.0 + 2.0, "both sides short"

        cs = slice(c0, c1 + 1)
        rs = slice(r0, r1 + 1)
        top_cov = cov[max(r0 - 12, 0):r0, cs].any()
        bot_cov = cov[r1 + 1:r1 + 13, cs].any()
        lef_cov = cov[rs, max(c0 - 12, 0):c0].any()
        rig_cov = cov[rs, c1 + 1:c1 + 13].any()
        if h < 0.3 * s or w < 0.3 * s:
            continue
        row, er, hr = centre(r0, r1, h, (top_cov, bot_cov))
        col, ec, hc = centre(c0, c1, w, (lef_cov, rig_cov))
        if hr:
            how.append(f"vertical: {hr}")
        if hc:
            how.append(f"horizontal: {hc}")
        found.append((col, row, er, ec, h, w, "; ".join(how)))
    res = []
    for col, row, er, ec, h, w, how in found:
        prec = 2.0 + yax.misfit + er
        y = float(yax.to_val(row))
        lo, hi = sorted([float(yax.to_val(row + prec)), float(yax.to_val(row - prec))])
        d = {"x": float(xax.to_val(col)), "y": y, "lo": lo, "hi": hi, "px": [col, row],
             "px_lo": row + prec, "px_hi": row - prec,
             "note": f"marker {h}x{w} px seen (full size {s:.0f}); y misfit {yax.misfit:.1f} px, x misfit "
                     f"{xax.misfit:.1f} px" + (f"; {how}" if how else "") + (f"; {note}" if note else "")}
        if error_bars:
            band = slice(int(round(col)) - 3, int(round(col)) + 4)
            colm = K.near(img, rgb, tol)[:, band].any(axis=1)
            half = s / 2.0
            top = int(round(row - half))
            r = top
            while r > 0 and colm[max(r - 3, 0):r].any():
                r -= 1
            top_end = r
            bot = int(round(row + half))
            r = bot
            Hh = len(colm)
            while r + 1 < Hh and colm[r + 1:r + 4].any():
                r += 1
            bot_end = r
            hidden = []
            if top_end >= top - 1:
                hidden.append("upper end inside the marker")
            if bot_end <= bot + 1:
                hidden.append("lower end inside the marker")
            if bot_end >= row0 - 2:
                hidden.append("lower end at the x axis")
            b_hi, b_lo = float(yax.to_val(top_end)), float(yax.to_val(bot_end))
            p = 3.0 + yax.misfit
            d.update({"bar_lo": b_lo, "bar_hi": b_hi,
                      "bar_lo_outer": float(yax.to_val(bot_end + p)), "bar_hi_outer": float(yax.to_val(top_end - p))})
            d["note"] += f"; error bar rows {top_end}-{bot_end}" + (f" ({', '.join(hidden)})" if hidden else "")
        res.append(d)
    if not at:
        return res
    out = []
    for x in at:
        x = float(x)
        if not res:
            out.append({"x": x, "y": None, "note": "no marker of this colour found"})
            continue
        xs = np.array([r["x"] for r in res])
        dd = np.abs(np.log10(xs / x)) if xlog else np.abs(xs - x)
        k = int(np.argmin(dd))
        lim = np.log10(snap) if xlog else snap
        if dd[k] > lim:
            out.append({"x": x, "y": None, "note": f"no marker of this colour seen near this x (nearest at {xs[k]:.4g}): "
                                                    "hidden under another series' marker or not plotted"})
            continue
        r = dict(res[k])
        r["note"] = f"marker found at x = {xs[k]:.4g}; " + r["note"]
        r["x"] = x
        out.append(r)
    return out
