"""Shared reading code for the bar charts, marker plots and model curves of Bennett et al. 2018
(Figs. 3, 4, 5, 6; PDF pp. 3-5). Everything is found in the image; the only numbers typed in are the
printed tick labels each reader passes.

Method
- axes: the y axis is the leftmost column whose dark run is nearly the longest in the crop; the x axis
  the lowest row whose dark run is nearly the longest in the lower half;
- ticks: short dark marks just outside the axis line (left of the y axis, below the x axis); they are
  matched in order to the printed labels and fitted by a straight line (log10 for a log axis); the rms
  misfit (px) goes into every interval. On a log axis with minor ticks only the longest marks (the
  labelled decades) are kept;
- bars: columns inside the plot whose pixels are mostly of one saturated colour form a bar. Its value is
  the centre of the dark outline on its top edge (read beside the error-bar stem). The error bar is the
  dark vertical stem through the bar's top: its ends are where the dark pixels stop going up and going
  down (inside the bar) from the top edge. A lower end that reaches the x axis is reported as hidden;
- markers: compact blobs of one colour (filled discs or squares) with a thin error bar of the same colour
  through them; a column cluster of the colour is one point: the marker is the rows where the colour is
  at least twice as wide as the stem; the bar ends are the extreme rows of the colour in that cluster;
- curves: pixels of the line's colour in the column at each x asked for (+-2 columns); the value is the
  centre of the run, the interval half the run height + 2 px + 2 x misfit.
"""
import numpy as np


def hsv(img):
    rgb = img[..., :3].astype(float) / 255.0
    mx, mn = rgb.max(axis=2), rgb.min(axis=2)
    d = mx - mn + 1e-9
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    h = np.where(mx == r, ((g - b) / d) % 6, np.where(mx == g, (b - r) / d + 2, (r - g) / d + 4)) * 60
    s = np.where(mx > 0, (mx - mn) / (mx + 1e-9), 0)
    return h, s, mx


def dark_mask(img):
    rgb = img[..., :3].astype(float)
    mx, mn = rgb.max(axis=2), rgb.min(axis=2)
    return (mx < 140) & (mx - mn < 50)


def stem_mask(img):
    """Dark pixels of any hue (an error-bar stem drawn over a coloured bar blends with it)."""
    return img[..., :3].max(axis=2) < 120


def colour_mask(img, hue, width=30, smin=0.4, vmin=0.3):
    h, s, v = hsv(img)
    dh = np.abs((h - hue + 180) % 360 - 180)
    return (dh < width) & (s > smin) & (v > vmin)


def any_colour(img, smin=0.4, vmin=0.3):
    _, s, v = hsv(img)
    return (s > smin) & (v > vmin)


def runs(v):
    m = np.concatenate([[False], np.asarray(v, bool), [False]]).astype(int)
    d = np.diff(m)
    return list(zip(np.flatnonzero(d == 1), np.flatnonzero(d == -1) - 1))


def groups(idx, gap=2):
    out = []
    for i in idx:
        if out and i - out[-1][-1] <= gap:
            out[-1].append(i)
        else:
            out.append([int(i)])
    return out


class Axes:
    pass


def calibrate(img, ylabels, xlabels=None, xlog=False, s=4.0):
    """s: pixels per 300-dpi pixel. Returns an Axes with the y map (and the x map if xlabels)."""
    dk = dark_mask(img)
    h, w = dk.shape
    best = np.zeros(w, int)
    for c in range(w):
        rr = runs(dk[:, c])
        if rr:
            best[c] = max(b - a for a, b in rr)
    top = best.max()
    xa = int(np.flatnonzero(best >= 0.85 * top)[0])
    cols = [c for c in range(xa, min(w, xa + int(6 * s))) if best[c] >= 0.85 * top]
    ax = Axes()
    ax.yl, ax.yr = min(cols), max(cols)
    # the x axis: where the y axis line ends at the bottom; its thickness read just right of the y axis
    ya_end = max(b for a, b in runs(dk[:, xa]) if b - a >= 0.85 * top)
    # (the row near that end with the longest dark run to the right of the y axis; its rows are the line)
    # (some panels draw the axes apart, with a gap at the corner: look a little below the y axis too)
    lo_r, hi_r = max(0, ya_end - int(8 * s)), min(h, ya_end + int(20 * s))
    lens = {}
    for r in range(lo_r, hi_r):
        rr = [b - a for a, b in runs(dk[r, ax.yr + 1:]) if a <= int(2 * s)]
        lens[r] = max(rr) if rr else 0
    L = max(lens.values())
    line = [r for r, v in lens.items() if v >= 0.8 * L]
    ax.xt, ax.xb = int(min(line)), int(max(line))
    # y ticks: rows where a band just left of the axis is dark
    band = dk[:, max(0, ax.yl - int(3 * s)):ax.yl - 1]
    trows = np.flatnonzero(band.mean(axis=1) > 0.6)
    ty = [float(np.mean(g)) for g in groups(trows) if len(g) < 4 * s]
    ty = sorted(ty, reverse=True)
    if len(ty) > len(ylabels):
        # the x axis line running past the y axis is not a tick
        ty = [t for t in ty if not (ax.xt - 2 * s <= t <= ax.xb + 2 * s)]
    if len(ty) == len(ylabels):
        ylab = list(ylabels)
    else:
        # some ticks hidden (by the x axis or a mark): the labels are evenly spaced, so match each found
        # tick to the label whose position it is at, counting the regular spacing from the top tick
        if len(ty) < 3 or len(ty) > len(ylabels):
            raise RuntimeError(f"expected {len(ylabels)} y ticks, found {len(ty)} at {ty}")
        d = float(np.min(np.diff(sorted(ty))))
        top_lab = sorted(ylabels)[-1]
        step = (sorted(ylabels)[-1] - sorted(ylabels)[0]) / (len(ylabels) - 1)
        tmin = min(ty)
        ylab = [top_lab - round((t - tmin) / d) * step for t in ty]
        if len(set(ylab)) != len(ylab) or min(ylab) < min(ylabels) - 1e-9:
            raise RuntimeError(f"cannot match the y ticks {ty} to {ylabels}")
    ax.ay, ax.by = np.polyfit(ylab, ty, 1)
    ax.ymis = float(np.sqrt(np.mean((np.polyval([ax.ay, ax.by], ylab) - np.array(ty)) ** 2)))
    ax.yticks = ty
    ax.xlog = xlog
    if xlabels is not None:
        lens = []
        for c in range(ax.yl, w):
            col = dk[ax.xb + 1:min(h, ax.xb + int(6 * s)), c]
            n = 0
            for v in col:
                if not v:
                    break
                n += 1
            lens.append(n)
        lens = np.array(lens)
        cand = np.flatnonzero(lens >= int(1.5 * s)) + ax.yl
        gs = [g for g in groups(cand) if len(g) < 4 * s]
        glen = [max(lens[np.array(g) - ax.yl]) for g in gs]
        if xlog:
            mx = max(glen)
            gs = [g for g, L in zip(gs, glen) if L >= 0.75 * mx]
        tx = [float(np.mean(g)) for g in gs]
        if len(tx) != len(xlabels):
            raise RuntimeError(f"expected {len(xlabels)} x ticks, found {len(tx)} at {tx}")
        lx = np.log10(xlabels) if xlog else np.asarray(xlabels, float)
        ax.ax_, ax.bx = np.polyfit(lx, tx, 1)
        ax.xmis = float(np.sqrt(np.mean((np.polyval([ax.ax_, ax.bx], lx) - np.array(tx)) ** 2)))
        ax.xticks = tx
    return ax


def y_of(ax, row):
    return (row - ax.by) / ax.ay


def col_of(ax, x):
    lx = np.log10(x) if ax.xlog else x
    return ax.ax_ * lx + ax.bx


def x_of(ax, col):
    v = (col - ax.bx) / ax.ax_
    return 10 ** v if ax.xlog else v


def _out(ax, x, row, half_px, col, extra=None):
    y = y_of(ax, row)
    lo, hi = sorted([y_of(ax, row + half_px), y_of(ax, row - half_px)])
    d = {"x": x, "y": float(y), "lo": float(lo), "hi": float(hi), "px": [float(col), float(row)]}
    if extra:
        d.update(extra)
    return d


def read_bars(img, ax, s=4.0, min_width=None):
    """All coloured bars left to right, with their dark error bars."""
    dk = dark_mask(img)
    sm = stem_mask(img)
    col = any_colour(img)
    h, w = dk.shape
    r0, r1 = 0, ax.xt - int(1 * s)
    frac = col[r0:r1, :].sum(axis=0)
    cand = np.flatnonzero(frac >= 2 * s)
    cand = cand[cand > ax.yr + 1]
    min_width = min_width or 6 * s
    bars = [g for g in groups(cand, gap=int(1.5 * s)) if len(g) >= min_width]
    out = []
    tol = 2.0 + 2 * ax.ymis
    for i, g in enumerate(bars, 1):
        c0, c1 = g[0], g[-1]
        cw = c1 - c0
        # top of the colour, column by column in the bar's inner part (the topmost coloured pixel:
        # error bars, caps and labels are dark, not coloured)
        tops = []
        for c in range(c0 + cw // 6, c1 - cw // 6):
            rr = np.flatnonzero(col[r0:r1, c])
            if rr.size:
                tops.append(rr[0])
        ctop = int(np.median(tops))
        cc = (c0 + c1) / 2
        # outline on the top edge, read beside the stem (a quarter of the way in)
        oc = int(c0 + cw / 4)
        r = ctop - 1
        while r > 0 and dk[r, oc]:
            r -= 1
        orow = (r + 1 + ctop - 1) / 2.0
        othick = ctop - 1 - r
        otop = r + 1
        res = _out(ax, i, orow, othick / 2 + tol, cc)
        # stem: the dark column nearest the centre in the rows just above the outline
        band = dk[max(0, otop - int(4 * s)):otop - int(1 * s), c0:c1 + 1]
        dcols = np.flatnonzero(band.mean(axis=0) > 0.5) + c0
        stem = None
        if dcols.size:
            sg = groups(dcols)
            sg.sort(key=lambda g: abs(np.mean(g) - cc))
            stem = sg[0]
            if len(stem) > 0.5 * cw:     # a cap just above the bar, not a stem: take its middle
                m = int(round(np.mean(stem)))
                stem = [m - 1, m, m + 1]
        if stem is not None:
            sc = int(round(np.mean(stem)))
            cols_ = slice(max(0, min(stem) - 1), max(stem) + 2)
            # going up
            r = ctop - 1
            gapn = 0
            last = r
            while r > 0:
                if sm[r, cols_].any():
                    last = r
                    gapn = 0
                else:
                    gapn += 1
                    if gapn > 2:
                        break
                r -= 1
            up = last
            # going down inside the bar
            r = ctop
            last = r
            gapn = 0
            while r < ax.xt:
                if sm[r, cols_].any():
                    last = r
                    gapn = 0
                else:
                    gapn += 1
                    if gapn > 2:
                        break
                r += 1
            down = last
            capw = 1.5 * s   # half the cap thickness, roughly
            e = tol + capw
            res["bar_hi"] = float(y_of(ax, up + capw))
            res["bar_hi_outer"] = float(y_of(ax, up + capw - e))
            if down >= ax.xt - 1:
                # hidden down to the axis: mirror the upper end
                res["bar_lo"] = float(2 * res["y"] - res["bar_hi"])
                res["bar_lo_outer"] = float(2 * res["y"] - res["bar_hi_outer"])
                res["note"] = "lower end of the error bar hidden down to the axis: taken as the mirror of the upper"
            else:
                res["bar_lo"] = float(y_of(ax, down - capw))
                res["bar_lo_outer"] = float(y_of(ax, down - capw + e))
            res["px_lo"] = float(up)
            res["px_hi"] = float(down)
        else:
            res["note"] = "no error-bar stem found above the bar"
        out.append(res)
    return out


def read_markers(img, ax, hue, s=4.0, xs=None):
    """Points of one colour: marker centre and the extreme rows of the colour in its column cluster."""
    m = colour_mask(img, hue)
    m[:, :ax.yr + 2] = False
    m[ax.xt - 1:, :] = False
    cols = np.flatnonzero(m.sum(axis=0) > 0)
    clus = [g for g in groups(cols, gap=int(2 * s)) if len(g) >= 3 * s]
    out = []
    tol = 2.0 + 2 * ax.ymis
    for g in clus:
        sub = m[:, g[0]:g[-1] + 1]
        widths = sub.sum(axis=1)
        rows = np.flatnonzero(widths > 0)
        big = np.flatnonzero(widths >= 0.6 * widths.max())

        def extent(bg):
            # the error bar: rows of the colour connected to the marker (gaps up to 8 px at 300 dpi, where a
            # marker of the other series covers the stem); anything further off is left out
            top, bot = bg[0], bg[-1]
            for rr_ in rows[::-1]:
                if rr_ < top and top - rr_ <= 8 * s:
                    top = rr_
            for rr_ in rows:
                if rr_ > bot and rr_ - bot <= 8 * s:
                    bot = rr_
            return top, bot

        # the marker: the tallest wide part (caps are thin) that has an error bar attached (a legend key
        # in the same columns has none)
        gs_ = [g_ for g_ in groups(big, gap=2) if len(g_) >= 3 * s]   # a marker is >= 3 px tall at 300 dpi, a cap thinner
        withbar = [g_ for g_ in gs_ if (lambda tb: tb[1] - tb[0])(extent(g_)) > len(g_) + 3 * s]
        if not withbar:
            # only caps or a legend key in these columns: the marker itself is covered by the other series
            out.append({"x": x_of(ax, (g[0] + g[-1]) / 2.0), "y": None,
                        "note": "marker covered by the other series' marker: not readable"})
            continue
        bg = max(withbar, key=len)
        top, bot = extent(bg)
        mrow = (bg[0] + bg[-1]) / 2.0
        ccol = g[0] + float(np.average(np.arange(sub.shape[1]), weights=sub[bg[0]:bg[-1] + 1].sum(axis=0)))
        x = x_of(ax, ccol)
        capw = 1.0 * s
        res = _out(ax, x, mrow, tol + 1.0, ccol)
        e = tol + capw
        res["bar_hi"] = float(y_of(ax, top + capw))
        res["bar_lo"] = float(y_of(ax, bot - capw))
        res["bar_hi_outer"] = float(y_of(ax, top + capw - e))
        res["bar_lo_outer"] = float(y_of(ax, bot - capw + e))
        res["px_lo"] = float(top)
        res["px_hi"] = float(bot)
        # SD bars are symmetric: an end much nearer the marker than the other was cut short where the
        # other series covers this one; it is taken as the mirror of the longer end
        up_len, dn_len = res["bar_hi"] - res["y"], res["y"] - res["bar_lo"]
        if min(up_len, dn_len) < 0.7 * max(up_len, dn_len):
            if up_len < dn_len:
                res["bar_hi"] = 2 * res["y"] - res["bar_lo"]
                res["bar_hi_outer"] = 2 * res["y"] - res["bar_lo_outer"]
                res["note"] = "upper end of the error bar hidden behind the other series: taken as the mirror of the lower"
            else:
                res["bar_lo"] = 2 * res["y"] - res["bar_hi"]
                res["bar_lo_outer"] = 2 * res["y"] - res["bar_hi_outer"]
                res["note"] = "lower end of the error bar hidden behind the other series: taken as the mirror of the upper"
        out.append(res)
    if xs is not None:
        # snap to the printed x positions asked for (the nearest point, within a quarter decade)
        snapped = []
        for xv in xs:
            near = [r for r in out if abs(np.log10(r["x"]) - np.log10(xv)) < 0.25] if ax.xlog else \
                   [r for r in out if abs(r["x"] - xv) < 0.25 * (xs[1] - xs[0])]
            if near:
                r = dict(min(near, key=lambda r: abs(r["x"] - xv)))
                if r["y"] is not None:
                    r["note"] = (r.get("note", "") + f"; read at x = {r['x']:.4g}, the point plotted at {xv}").strip("; ")
                r["x"] = xv
                snapped.append(r)
            else:
                snapped.append({"x": xv, "y": None, "note": "no marker of this colour found here"})
        out = snapped
    return out


def read_curve(img, ax, hue, at, s=4.0, pick="only"):
    """pick: 'only' the run of the colour (the median if several), 'low' the lowest run, 'high' the highest."""
    m = colour_mask(img, hue)
    m[:, :ax.yr + 2] = False
    out = []
    tol = 2.0 + 2 * ax.ymis
    for x in at:
        c = int(round(col_of(ax, x)))
        rr = []
        for cc in range(c - 2, c + 3):
            rr += runs(m[:ax.xb, cc])
        if not rr:
            out.append({"x": x, "y": None, "note": "no pixel of the line's colour in this column (hidden)"})
            continue
        rr = groups(sorted(set(r for a, b in rr for r in range(a, b + 1))), gap=2)
        if pick == "low":
            g = rr[-1]
        elif pick == "high":
            g = rr[0]
        else:
            g = rr[len(rr) // 2]
        row = (g[0] + g[-1]) / 2.0
        half = (g[-1] - g[0]) / 2.0
        out.append(_out(ax, x, row, half + tol, c))
    return out
