"""Shared helpers for the schroder2024 figure readers (imported by each reader by path).

Everything is measured on the rendered crop: axis spines are the longest dark straight runs, tick marks are
short dark runs just outside a spine, and the printed tick labels (typed in each reader, the only values
from the paper) are matched to the ticks in order. Markers, bars and lines are found by their colour.
"""

import numpy as np
from scipy import ndimage


def gray(img):
    return np.asarray(img, dtype=float)[..., :3].mean(axis=2)


def dark_mask(img, thr=90):
    return gray(img) < thr


def color_mask(img, rgb, tol=40):
    a = np.asarray(img, dtype=float)[..., :3]
    return np.sqrt(((a - np.array(rgb, dtype=float)) ** 2).sum(axis=2)) < tol


def runs(v):
    idx = np.flatnonzero(v)
    if idx.size == 0:
        return []
    groups = np.split(idx, np.flatnonzero(np.diff(idx) > 1) + 1)
    return [(int(g[0]), int(g[-1])) for g in groups]


class Cal:
    """A linear (or log10) map from pixel to value, fitted to (pixel, value) tick pairs."""

    def __init__(self, pix, vals, log=False):
        self.log = log
        p = np.asarray(pix, float)
        u = np.log10(vals) if log else np.asarray(vals, float)
        self.k, self.b = np.polyfit(p, u, 1)
        self.misfit_px = float(np.max(np.abs(p - (u - self.b) / self.k)))
        self.pix, self.vals = list(p), list(vals)

    def val(self, p):
        u = self.k * p + self.b
        return 10 ** u if self.log else u

    def pix_of(self, v):
        u = np.log10(v) if self.log else v
        return (u - self.b) / self.k

    def per_px(self):
        return abs(self.k)


def y_spine(d, left_frac=0.5):
    """Column range of the y spine: the column (in the left part) with the longest dark vertical run."""
    h, w = d.shape
    best = (0, 0, 0, 0)
    for c in range(int(w * left_frac)):
        for a, b in runs(d[:, c]):
            if b - a > best[0]:
                best = (b - a, c, a, b)
    L, c, a, b = best
    cols = [cc for cc in range(max(0, c - 40), min(w, c + 40))
            if any(bb - aa > 0.8 * L for aa, bb in runs(d[:, cc]))]
    return min(cols), max(cols), a, b


def x_spine(d, bottom_frac=0.3):
    """Row range of the x spine: the row (in the lower part) with the longest dark horizontal run."""
    h, w = d.shape
    best = (0, 0, 0, 0)
    for r in range(int(h * bottom_frac), h):
        for a, b in runs(d[r]):
            if b - a > best[0]:
                best = (b - a, r, a, b)
    L, r, a, b = best
    rows = [rr for rr in range(max(0, r - 40), min(h, r + 40))
            if any(bb - aa > 0.8 * L for aa, bb in runs(d[rr]))]
    return min(rows), max(rows), a, b


def y_ticks(d, spine_left, r0, r1, length=(12, 60)):
    """Rows of tick marks drawn left of the y spine between rows r0 and r1."""
    win = d[:, max(0, spine_left - length[1]):spine_left - 2]
    full = win[:, -length[0]:].mean(axis=1) > 0.9
    full[:max(0, r0 - 30)] = False
    full[r1 + 30:] = False
    return [0.5 * (a + b) for a, b in runs(full) if b - a < 40]


def x_ticks(d, spine_bottom, c0, c1, length=(12, 60), side="below"):
    """Columns of tick marks drawn just below (or above) the x spine between columns c0 and c1."""
    if side == "below":
        win = d[spine_bottom + 2:spine_bottom + 2 + length[0], :]
    else:
        win = d[spine_bottom - 2 - length[0]:spine_bottom - 2, :]
    full = win.mean(axis=0) > 0.9
    full[:max(0, c0 - 30)] = False
    full[c1 + 30:] = False
    return [0.5 * (a + b) for a, b in runs(full) if b - a < 40]


def match(ticks, labels, what, log=False):
    """Fit a calibration to ticks matched in order to the printed labels (bottom-to-top / left-to-right)."""
    if len(ticks) != len(labels):
        raise ValueError(f"{what}: found {len(ticks)} ticks {ticks}, expected {len(labels)}")
    return Cal(ticks, labels, log=log)


def y_cal(img, labels, thr=90, left_frac=0.5, tick_len=(12, 60)):
    """y calibration from the left spine's ticks; labels from bottom to top."""
    d = dark_mask(img, thr)
    sl, sr, a, b = y_spine(d, left_frac)
    t = sorted(y_ticks(d, sl, a, b, tick_len), reverse=True)
    return match(t, labels, "y"), (sl, sr, a, b)


def blobs(mask, min_area=200):
    lab, n = ndimage.label(mask)
    out = []
    for i, sl in enumerate(ndimage.find_objects(lab), start=1):
        m = lab[sl] == i
        area = int(m.sum())
        if area < min_area:
            continue
        rows, cols = np.nonzero(m)
        out.append({"r0": sl[0].start, "r1": sl[0].stop - 1, "c0": sl[1].start, "c1": sl[1].stop - 1,
                    "rc": sl[0].start + rows.mean(), "cc": sl[1].start + cols.mean(), "area": area})
    return out


def marker_centres(img, rgb, tol=40, min_area=300, box=None, diam=None):
    """Centres of round markers of one colour. The row is the middle of the blob's vertical extent in its
    middle columns (robust to a line crossing it at the side); blobs taller than 1.6 marker diameters
    (two markers merged vertically) are reported with both ends."""
    m = color_mask(img, rgb, tol)
    if box is not None:
        c0, r0, c1, r1 = box
        z = np.zeros_like(m)
        z[r0:r1, c0:c1] = m[r0:r1, c0:c1]
        m = z
    m = ndimage.binary_closing(m, iterations=2)
    m = ndimage.binary_fill_holes(m)
    out = []
    lab, _ = ndimage.label(m)
    for bl in blobs(m, min_area):
        sub = m[bl["r0"]:bl["r1"] + 1, bl["c0"]:bl["c1"] + 1]
        # a disk is widest across its centre: the centre row is the middle of the widest rows, and the
        # centre column the middle of the tallest columns (robust to a cut on one side by a spine or line)
        wr = sub.sum(axis=1)
        hc = sub.sum(axis=0)
        rows = np.flatnonzero(wr >= wr.max() - 1)
        cols = np.flatnonzero(hc >= hc.max() - 1)
        # a whole marker: the middle of its extent (a dotted line crossing it changes widths, not extent)
        out.append({"col": bl["c0"] + 0.5 * (cols[0] + cols[-1]), "row": 0.5 * (bl["r0"] + bl["r1"]),
                    "row_widest": bl["r0"] + 0.5 * (rows[0] + rows[-1]),
                    "r0": bl["r0"], "r1": bl["r1"],
                    "w": bl["c1"] - bl["c0"] + 1, "h": bl["r1"] - bl["r0"] + 1, "area": bl["area"]})
    return out


def point(x, y, half, col, row, note, **kw):
    r = {"x": float(x), "y": float(y), "lo": float(y - half), "hi": float(y + half), "px": [float(col), float(row)],
         "note": note}
    r.update(kw)
    return r


def tick_columns(d, spine_bottom, c0, c1, min_len):
    """Columns of tick marks below the x spine at least min_len pixels long, with their lengths."""
    h = d.shape[0]
    out = []
    lens = []
    for c in range(max(0, c0 - 30), min(d.shape[1], c1 + 30)):
        n = 0
        r = spine_bottom + 1
        while r < h and d[r, c]:
            n += 1
            r += 1
        lens.append(n)
    lens = np.array(lens)
    base = max(0, c0 - 30)
    for a, b in runs(lens >= min_len):
        if b - a < 40:
            out.append((base + 0.5 * (a + b), int(lens[a:b + 1].max())))
    return out


def log_x_cal(image, decades, thr=90, major_len=None):
    """x calibration of a log10 axis from its labelled decade ticks (the longest ticks), checked against the
    minor ticks (2..9 x each decade), whose largest deviation from the fit is the misfit."""
    d = dark_mask(image, thr)
    xr0, xr1, xc0, xc1 = x_spine(d)
    ticks = tick_columns(d, xr1, xc0, xc1, 6)
    longest = max(n for _, n in ticks)
    major = [c for c, n in ticks if n >= 0.8 * longest]
    minor = [c for c, n in ticks if n < 0.8 * longest]
    cal = match(major, decades, "x decades", log=True)
    # the minor ticks: each must sit at k x 10^n
    dev = 0.0
    for c in minor:
        u = np.log10(cal.val(c))
        k = 10 ** (u - np.floor(u))
        kk = round(k)
        if 2 <= kk <= 9:
            dev = max(dev, abs(c - cal.pix_of(kk * 10 ** np.floor(u))))
    cal.misfit_px = max(cal.misfit_px, dev)
    return cal, (xr0, xr1, xc0, xc1)


def drop_legend_entries(image, m, thr=90):
    """Remove from a colour mask the connected pieces that are legend entries: black label text starts
    within 200 px to their right on their own rows."""
    d = dark_mask(image, thr)
    lab, n = ndimage.label(m)
    out = m.copy()
    for i, sl in enumerate(ndimage.find_objects(lab), start=1):
        r0, r1, c1 = sl[0].start, sl[0].stop, sl[1].stop
        rr0 = r0 + (r1 - r0) // 4
        rr1 = r1 - (r1 - r0) // 4
        strip = d[rr0:rr1, c1 + 10:c1 + 200]
        if strip.size and strip.mean() > 0.03 and (sl[1].stop - sl[1].start) > 1.5 * (r1 - r0) * 0.5:
            out[lab == i] = False
    return out


def _vertical_run(m, occl, col, row, step, gap=3, half=3):
    """From (row, col) walk up (step -1) or down (+1) while the colour mask is set in a strip of columns.
    Returns the last row of colour and whether the run ended against another ink (occluded)."""
    h = m.shape[0]
    c0, c1 = int(col) - half, int(col) + half + 1
    last = row
    r = row
    miss = 0
    while 0 <= r + step < h:
        r += step
        if m[r, c0:c1].any():
            last, miss = r, 0
        elif occl[r, c0:c1].any():  # other ink drawn over the bar: the bar may go on beyond it
            continue
        else:
            miss += 1
            if miss > gap:
                break
    nxt = last + step
    occluded = 0 <= nxt < h and occl[nxt, c0:c1].any()
    return last, occluded


def read_errorbar_series(image, ycal, xcal, rgb, at, tol=40, thr=90, max_dx=25, other_ink=None,
                         marker_min_r=None, what="marker"):
    """Markers of one colour at the x positions `at`, each with its vertical error bar.
    The marker centre is the deepest point (distance transform) of the colour blob nearest the expected
    column; the bar ends are where the colour stops above and below it in a 7-px strip through the centre.
    A bar end that stops against other ink (another series drawn on top) is widened (outer end) through
    that ink; a bar no longer than the marker is reported as at most the marker."""
    inks = rgb if isinstance(rgb, list) else [rgb]  # a series may be drawn in a solid and a translucent shade
    mm = np.zeros(image.shape[:2], bool)
    for ink in inks:
        mm |= color_mask(image, ink, tol)
    m = drop_legend_entries(image, mm, thr)
    occl = dark_mask(image, thr)
    for o in other_ink or []:
        occl |= color_mask(image, o, 60)
    occl &= ~m
    dt = ndimage.distance_transform_edt(m)
    found = []
    for x in at:
        c = xcal.pix_of(x)
        c0, c1 = int(c - max_dx), int(c + max_dx) + 1
        win = dt[:, c0:c1]
        r_best, k = np.unravel_index(np.argmax(win), win.shape)
        found.append((x, c, c0, win, float(win[r_best, k])))
    R = float(np.median([f[4] for f in found]))  # a whole marker's radius
    out = []
    unit_y = ycal.per_px()
    for x, c, c0, win, rad in found:
        if marker_min_r is not None and rad < marker_min_r:
            out.append({"x": float(x), "y": None, "note": f"no {what} within {max_dx} px of x (deepest {rad:.0f} px)"})
            continue
        deep = np.argwhere(win >= rad - 1)
        rc = float(deep[:, 0].mean())
        cc = c0 + float(deep[:, 1].mean())
        cut = rad < R - 2.5
        if cut:  # partly covered by a marker drawn over it: fit a circle of radius R to its free edge
            r_lo, r_hi = int(rc - 2 * R), int(rc + 2 * R)
            sub = m[r_lo:r_hi, int(cc - 2 * R):int(cc + 2 * R)]
            edge = sub & ~ndimage.binary_erosion(sub)
            near_occ = ndimage.binary_dilation(occl[r_lo:r_hi, int(cc - 2 * R):int(cc + 2 * R)], iterations=2)
            pts = np.argwhere(edge & ~near_occ)
            best = (1e18, rc, cc)
            for dr in np.arange(-R, R + 0.5, 0.5):
                for dc in np.arange(-R, R + 0.5, 0.5):
                    pr, pc = rc - r_lo + dr, cc - int(cc - 2 * R) + dc
                    dd = np.hypot(pts[:, 0] - pr, pts[:, 1] - pc)
                    near = dd < R + 4  # the arc of this marker, not the line or bar leaving it
                    if near.sum() < 10:
                        continue
                    e = float(np.mean((dd[near] - (R - 0.5)) ** 2)) - 0.01 * near.sum()
                    if e < best[0]:
                        best = (e, rc + dr, cc + dc)
            rc, cc = best[1], best[2]
        y = ycal.val(rc)
        top, occ_t = _vertical_run(m, occl, cc, int(rc), -1)
        bot, occ_b = _vertical_run(m, occl, cc, int(rc), +1)
        note = f"{what} radius {rad:.0f} px at column {cc:.0f} (expected {c:.0f}); x misfit {xcal.misfit_px:.1f} px, y misfit {ycal.misfit_px:.2f} px"
        half = (2 + ycal.misfit_px + (0.25 * R if cut else 0)) * unit_y
        if cut:
            note += f"; marker partly covered (depth {rad:.0f} of {R:.0f} px): centre from a circle fitted to its free edge"
        r = point(x, y, half, cc, rc, note)
        hidden = (rc - top) <= R + 2 and (bot - rc) <= R + 2
        if hidden:  # the bar does not show beyond the marker: at most the marker
            hi_v, lo_v = ycal.val(rc - R), ycal.val(rc + R)
            r.update(bar_lo=float(lo_v), bar_hi=float(hi_v), bar_lo_outer=float(lo_v - half),
                     bar_hi_outer=float(hi_v + half), px_lo=float(rc - R), px_hi=float(rc + R))
            r["note"] += "; error bar hidden inside the marker: reported as at most the marker"
        else:
            top_o, bot_o = top, bot
            if occ_t:  # walk through the other ink to the paper
                rr = top - 1
                while rr > 0 and (occl[rr, int(cc) - 3:int(cc) + 4].any() or m[rr, int(cc) - 3:int(cc) + 4].any()):
                    rr -= 1
                top_o = rr
                r["note"] += "; upper bar end hidden behind other ink, outer end widened through it"
            if occ_b:
                rr = bot + 1
                while rr < m.shape[0] - 1 and (occl[rr, int(cc) - 3:int(cc) + 4].any() or m[rr, int(cc) - 3:int(cc) + 4].any()):
                    rr += 1
                bot_o = rr
                r["note"] += "; lower bar end hidden behind other ink, outer end widened through it"
            hi_v, lo_v = ycal.val(top), ycal.val(bot)
            hi_o, lo_o = ycal.val(top_o) + half, ycal.val(bot_o) - half
            # an end hidden behind other ink is taken as the mirror of the visible end (a symmetric SD bar),
            # its outer limit through the covering ink
            if occ_b and not occ_t:
                lo_v = 2 * y - hi_v
                lo_o = min(lo_o, lo_v - half)
                r["note"] += " (lower end taken as the mirror of the upper)"
            if occ_t and not occ_b:
                hi_v = 2 * y - lo_v
                hi_o = max(hi_o, hi_v + half)
                r["note"] += " (upper end taken as the mirror of the lower)"
            r.update(bar_lo=float(min(lo_v, y)), bar_hi=float(max(hi_v, y)),
                     bar_lo_outer=float(min(lo_o, lo_v, y) - 0), bar_hi_outer=float(max(hi_o, hi_v, y)),
                     px_lo=float(ycal.pix_of(max(hi_v, y))), px_hi=float(ycal.pix_of(min(lo_v, y))))
        out.append(r)
    return out


def read_hline(image, ycal, xcal, rgb, at, tol=50, thr=90, what="line"):
    """A (horizontal) line of one colour read at the x positions `at`: the middle of its colour run in the
    column at x, +- half its thickness, 1 px and the calibration misfit. Legend samples are left out."""
    m = drop_legend_entries(image, color_mask(image, rgb, tol), thr)
    out = []
    unit = ycal.per_px()
    for x in at:
        c = int(round(xcal.pix_of(x)))
        rr = runs(m[:, c])
        if not rr:
            out.append({"x": float(x), "y": None, "note": f"no {what} in the column at x (covered?)"})
            continue
        a, b = max(rr, key=lambda t: t[1] - t[0])
        rc = 0.5 * (a + b)
        half = (0.5 * (b - a + 1) + 1 + ycal.misfit_px) * unit
        out.append(point(x, ycal.val(rc), half, c, rc,
                         f"{what} {b - a + 1} px thick at column {c}; y misfit {ycal.misfit_px:.2f} px"))
    return out


def lin_x_cal(image, labels, thr=90, min_len=12):
    """x calibration of a linear axis from the tick marks below the x spine, matched in order to labels."""
    d = dark_mask(image, thr)
    xr0, xr1, xc0, xc1 = x_spine(d)
    ticks = [c for c, n in tick_columns(d, xr1, xc0, xc1, min_len)]
    return match(ticks, labels, "x"), (xr0, xr1, xc0, xc1)


def read_hist(image, ylabels, xlabels, inks, tol=30, thr=90, what="bar"):
    """A histogram of one series drawn as contiguous bars. `inks` are the colours in which this series' bars
    show (its own colour and its overlap colour with another series drawn over it). The height in each
    column is the top of those inks above the x spine; bins are cut where the height steps, their width is
    the commonest narrow step, and each bin's height is the median over its inner columns. Bins of zero
    height between the first and last bar are reported as 0 (+- 1 px). The y axis is calibrated on its
    labelled ticks; the baseline (top of the x spine) must fall at 0, and its offset is the misfit."""
    d = dark_mask(image, thr)
    xcal, (xr0, xr1, xc0, xc1) = lin_x_cal(image, xlabels, thr)
    ycal, (sl, sr, ya, yb) = y_cal(image, ylabels, thr)
    base = xr0  # first row of the spine: the bars show down to it
    zero_off = abs(ycal.pix_of(0.0) - 0.5 * (xr0 + xr1))  # y = 0 lies on the spine's centre line
    ycal.misfit_px = max(ycal.misfit_px, zero_off)
    m = np.zeros(d.shape, bool)
    for ink in inks:
        m |= color_mask(image, ink, tol)
    m = drop_legend_entries(image, m, thr)
    m[base:, :] = False
    cols = np.arange(sr + 3, xc1)
    h = np.zeros(len(cols))
    for i, c in enumerate(cols):
        rr = np.flatnonzero(m[:base, c])
        if rr.size and base - rr.max() <= 3:  # a bar touches the baseline
            # top of the run that reaches the baseline, bridging gaps of up to 4 px (edges between the inks)
            rs = runs(m[:base, c])
            top = rs[-1][0]
            for a, b in reversed(rs[:-1]):
                if top - b <= 5:
                    top = a
                else:
                    break
            h[i] = base - top
    nz = np.flatnonzero(h > 1)
    if nz.size == 0:
        return []
    L0, R0 = cols[nz[0]], cols[nz[-1]] + 1
    steps = [cols[nz[0]]]
    for i in range(nz[0] + 1, nz[-1] + 1):
        if abs(h[i] - h[i - 1]) > 2:
            steps.append(cols[i])
    steps.append(R0)
    widths = np.diff(steps)
    small = widths[widths >= 5]
    wmin = small.min()
    w = float(np.median(small[small <= 1.5 * wmin]))
    nb = int(round((R0 - L0) / w))
    w = (R0 - L0) / nb  # the bins tile the bars exactly
    unit = ycal.per_px()
    out = []
    for k in range(nb):
        a, b = L0 + k * w, L0 + (k + 1) * w
        inner = (cols >= a + 0.25 * w) & (cols <= b - 0.25 * w)
        hh = float(np.median(h[inner]))
        xc = 0.5 * (a + b)
        y = ycal.val(base - hh) if hh > 0 else 0.0
        half = (1.5 + ycal.misfit_px) * unit
        out.append(point(xcal.val(xc), y, half, xc, base - hh,
                         f"{what} {k + 1} of {nb}, columns {a:.0f}-{b:.0f} (bin width {w * abs(xcal.k):.4f}); "
                         f"x misfit {xcal.misfit_px:.2f} px, baseline offset {zero_off:.1f} px"))
    return out


def read_grouped_bars(image, ylabels, n_groups, rgb, tol=40, thr=90, error_bars=True, what="bar"):
    """One bar of colour `rgb` in each of n_groups categorical groups (x = 1..n_groups, the tick marks below
    the x spine). The bar is found among the colour's columns within 75 px of the group's tick; it is read
    in its middle column from the zero line to its far end. A black error bar drawn over the end (mean +- SD)
    hides that end: the value is then the middle of the black run, and the run's ends are the error bar."""
    d = dark_mask(image, thr)
    ycal, (sl, sr, ya, yb) = y_cal(image, ylabels, thr)
    xr0, xr1, xc0, xc1 = x_spine(d)
    ticks = x_ticks(d, xr1, xc0, xc1)
    if len(ticks) != n_groups:
        raise ValueError(f"found {len(ticks)} x ticks {ticks}, expected {n_groups}")
    m = color_mask(image, rgb, tol)
    m[xr0 - 2:, :] = False
    blk = gray(image) < 60
    zero = ycal.pix_of(0.0)
    # bars stand on the zero line: keep only colour pieces that reach it (legend patches do not)
    lab, _ = ndimage.label(m)
    keep = set(np.unique(lab[int(zero) - 4:int(zero) + 5, :])) - {0}
    m = np.isin(lab, list(keep))
    unit = ycal.per_px()
    out = []
    for j, t in enumerate(ticks, start=1):
        cols = [c for c in range(int(t - 75), int(t + 76)) if m[:, c].any()]
        if not cols:
            out.append({"x": float(j), "y": None, "note": f"no {what} near tick {j}"})
            continue
        # the run of columns nearest the tick (a group has one bar of each colour)
        groups = runs(np.isin(np.arange(int(t - 75), int(t + 76)), cols))
        a, b = min(groups, key=lambda g: abs(0.5 * (g[0] + g[1]) + int(t - 75) - t))
        cc = int(round(0.5 * (a + b))) + int(t - 75)
        rows = np.flatnonzero(m[:, cc - 2:cc + 3].any(axis=1))
        if rows.size == 0:
            out.append({"x": float(j), "y": None, "note": f"no {what} in its middle column"})
            continue
        up = rows.min() < zero - 3
        end = rows.min() if up else rows.max()
        # black at the end of the bar: an error bar
        k = end - 1 if up else end + 1
        bl = blk[:, cc - 2:cc + 3].any(axis=1)
        note = f"{what} at column {cc}; y misfit {ycal.misfit_px:.2f} px"
        half = (2 + ycal.misfit_px) * unit
        bar = None
        if error_bars and (bl[max(0, k - 2):k + 3].any() or bl[end]):
            # the black run touching the bar end, bridging 2 px
            r0 = r1 = k if bl[k] else end
            while r0 - 1 >= 0 and (bl[r0 - 1] or (r0 - 2 >= 0 and bl[r0 - 2])):
                r0 -= 1
            while r1 + 1 < len(bl) and (bl[r1 + 1] or (r1 + 2 < len(bl) and bl[r1 + 2])):
                r1 += 1
            if abs(r0 - zero) < 3 or abs(r1 - zero) < 3:
                r0, r1 = min(r0, int(zero)), max(r1, int(zero))
            bar = (r0, r1)
            inside = r0 <= end <= r1 or abs(end - (r1 if up else r0)) <= 2
            if inside:  # the bar end is under the black: take its middle
                yr = 0.5 * (r0 + r1)
                note += "; bar end under its error bar: read at the error bar's middle"
            else:
                yr = end
        else:
            yr = end
        y = ycal.val(yr)
        r = point(j, y, half, cc, yr, note)
        if bar is not None:
            hi_v, lo_v = ycal.val(bar[0]), ycal.val(bar[1] + 1)
            r.update(bar_lo=float(min(lo_v, y)), bar_hi=float(max(hi_v, y)),
                     bar_lo_outer=float(min(lo_v, y) - half), bar_hi_outer=float(max(hi_v, y) + half),
                     px_lo=float(bar[0]), px_hi=float(bar[1]))
        elif error_bars:
            r.update(bar_lo=float(y - half), bar_hi=float(y + half), bar_lo_outer=float(y - 2 * half),
                     bar_hi_outer=float(y + 2 * half))
            r["note"] += "; no error bar visible: reported as at most the reading precision"
        out.append(r)
    return out


def read_dots(image, ylabels, rgb, n_cols, tol=40, min_area=300, thr=90, max_dx=None, xs=None,
              hidden_ok_rgb=None, what="marker"):
    """One marker of colour `rgb` per categorical column (x = 1..n_cols, the columns' tick marks below the
    x spine, left to right). The marker nearest each tick (horizontally, within max_dx) is taken.
    If hidden_ok_rgb is given, a column without a marker of this colour but with one of that colour (drawn
    on top) is reported at the covering marker, its interval widened to the covering marker's radius."""
    ycal, (sl, sr, ya, yb) = y_cal(image, ylabels, thr)
    d = dark_mask(image, thr)
    xr0, xr1, xc0, xc1 = x_spine(d)
    ticks = x_ticks(d, xr1, xc0, xc1)
    if len(ticks) != n_cols:
        raise ValueError(f"found {len(ticks)} x ticks {ticks}, expected {n_cols}")
    sp = np.median(np.diff(ticks)) if n_cols > 1 else 100.0
    max_dx = max_dx or 0.5 * sp
    box = (sr + 4, 0, image.shape[1], xr0 - 2)
    def drop_legend(ms):
        # legend markers are drawn larger than the plotted ones: leave out blobs above 1.2 x the median size
        if len(ms) < 3:
            return ms
        # (by the smaller side: a marker merged with a dotted line is tall but not wide)
        med = float(np.median([max(m["w"], m["h"]) for m in ms]))
        return [m for m in ms if min(m["w"], m["h"]) <= 1.2 * med]

    ms = drop_legend(marker_centres(image, rgb, tol, min_area, box))
    cover = drop_legend(marker_centres(image, hidden_ok_rgb, tol, min_area, box)) if hidden_ok_rgb is not None else []
    full = float(np.median([max(mm["h"], mm["w"]) for mm in ms])) if ms else 1.0  # a full marker's diameter
    out = []
    unit = ycal.per_px()
    for j, t in enumerate(ticks, start=1):
        x = j if xs is None else xs[j - 1]
        near = [m for m in ms if abs(m["col"] - t) <= max_dx]
        if near:
            m = min(near, key=lambda m: abs(m["col"] - t))
            cut = m["h"] < full - 2.5  # a marker cut by another one is less sure in its centre
            row = m["row"]
            if cut:  # covered on one side (by markers drawn later or by the spine): centre from the whole cap
                c0, c1 = int(m["col"] - 0.2 * m["w"]), int(m["col"] + 0.2 * m["w"]) + 1
                above = gray(image[max(0, m["r0"] - 4):max(1, m["r0"] - 2), c0:c1])
                if above.size and above.mean() > 200:  # white above: the top cap is whole
                    row = m["r0"] + 0.5 * full
                else:  # covered from above: the bottom cap is whole
                    row = m["r1"] - 0.5 * full
            half = (3 + ycal.misfit_px + (0.1 * full if cut else 0)) * unit
            out.append(point(x, ycal.val(row), half, m["col"], row,
                             f"{what} centre, {m['w']}x{m['h']} px" + ("; partly covered" if cut else "")
                             + f"; y misfit {ycal.misfit_px:.2f} px"))
            continue
        cn = [m for m in cover if abs(m["col"] - t) <= max_dx]
        if cn:
            m = min(cn, key=lambda m: abs(m["col"] - t))
            half = (3 + ycal.misfit_px + 0.5 * m["h"]) * unit
            out.append(point(x, ycal.val(m["row"]), half, m["col"], m["row"],
                             f"{what} hidden under the marker drawn over it; read at that marker, +- its radius"))
            continue
        out.append({"x": float(x), "y": None, "note": f"no {what} found near tick {j}"})
    return out
