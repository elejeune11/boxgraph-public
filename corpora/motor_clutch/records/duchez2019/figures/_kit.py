"""Shared reading code for the duchez2019 figures (vector plots rendered at high dpi).

Everything is found in the image; a figure's file gives only the printed tick labels and
which of the things found it reads.

Axis: the y axis is the longest dark vertical line in the left part of the crop. Its tick
marks are short dark horizontal runs touching it (on either side). The printed labels are
matched to them top to bottom and a straight line is fitted; the misfit is carried into
every interval.

Bars (`read_bars`): a bar is a group of columns holding coloured (saturated) pixels that
reach the zero line; solid and stippled bars alike. Its value edge is the horizontal black
outline line farthest from the zero line across the bar's width; the value is read at the
centre of that line. The interval is half the line's thickness, the axis misfit and the
tilt of the zero line (its row under the bar against the row of the zero tick).
The error bar is the dark vertical stem continuing beyond the value edge at the bar's
centre; its end (the cap) gives one end of the bar; the other end, hidden inside the bar,
is taken as the mirror. Outer ends are widened by the cap's half thickness and the misfit.

Stacked proportion bars (`read_stacked`): the value is the top of the dark (saturated,
not pastel) fill in each bar.

Box plots (`read_boxes`): a box is a group of columns with coloured pixels; the median is
the row where the notched box is narrowest (the notch waist), the quartiles its top and
bottom rows.

Markers (`read_markers`): open grey markers with error bars on a time axis; see its docstring.
"""
import numpy as np


def gray(image):
    return image[..., :3].astype(float).mean(axis=2)


def dark_mask(image, thr=110):
    """Black ink: every channel dark (so saturated colour fills do not count)."""
    return image[..., :3].max(axis=2) < thr


def saturated_mask(image, sat=80):
    im = image[..., :3].astype(int)
    return (im.max(axis=2) - im.min(axis=2)) > sat


def runs(v, gap=0):
    """(start, end exclusive) of runs of True in a 1-D boolean array, bridging gaps <= gap."""
    idx = np.flatnonzero(v)
    if idx.size == 0:
        return []
    out = []
    s = p = idx[0]
    for i in idx[1:]:
        if i - p > gap + 1:
            out.append((s, p + 1))
            s = i
        p = i
    out.append((s, p + 1))
    return out


class Axis:
    def __init__(self, pix, vals):
        pix = np.asarray(pix, float)
        vals = np.asarray(vals, float)
        self.a, self.b = np.polyfit(pix, vals, 1)
        fit = self.a * pix + self.b
        self.misfit_val = float(np.max(np.abs(fit - vals))) if len(pix) > 2 else 0.0
        self.per_px = abs(self.a)
        self.ticks = list(pix)

    def __call__(self, p):
        return float(self.a * p + self.b)

    def row(self, v):
        return (v - self.b) / self.a


def find_vertical_axis(image, frac=0.35, x_from=0):
    d = dark_mask(image)
    W = d.shape[1]
    lo = x_from
    hi = max(lo + 5, int(W * frac))
    best = None
    for c in range(lo, hi):
        rr = runs(d[:, c])
        if not rr:
            continue
        L = max(e - s for s, e in rr)
        if best is None or L > best[0]:
            best = (L, c)
    L, c = best
    cols = [cc for cc in range(max(0, c - 30), min(W, c + 30))
            if any(e - s >= 0.9 * L for s, e in runs(d[:, cc]))]
    c0, c1 = min(cols), max(cols)
    s, e = max(runs(d[:, c]), key=lambda r: r[1] - r[0])
    return c0, c1, s, e


def y_axis(image, labels, tick_len=12, x_from=0, frac=0.35):
    """Calibrate the y axis from its ticks; `labels` are the printed labels, top to bottom."""
    d = dark_mask(image)
    c0, c1, s, e = find_vertical_axis(image, frac=frac, x_from=x_from)
    W = d.shape[1]
    # a tick may start a pixel or two away from the axis line (rendering): test from 4 px off it
    right = d[:, c1 + 4:min(W, c1 + 4 + tick_len)].mean(axis=1) >= 0.8
    left = (d[:, max(0, c0 - 3 - tick_len):c0 - 3].mean(axis=1) >= 0.8 if c0 - 3 - tick_len >= 0
            else np.zeros(d.shape[0], bool))
    hit = (right | left)
    hit[:max(0, s - 3)] = False
    hit[e + 3:] = False
    centres = [(a + b - 1) / 2 for a, b in runs(hit)]
    if len(centres) != len(labels):
        raise RuntimeError(f"found {len(centres)} y ticks at rows {[round(c) for c in centres]}, "
                           f"expected {len(labels)} labels {labels}")
    # a label given as None is a tick left out of the calibration (one drawn off the scale)
    used = [(c, float(v)) for c, v in zip(centres, labels) if v is not None]
    ax = Axis([c for c, _ in used], [v for _, v in used])
    ax.all_ticks = centres
    ax.skipped = [(c, ax(c)) for c, v in zip(centres, labels) if v is None]
    ax.col0, ax.col1, ax.top, ax.bottom = c0, c1, s, e
    return ax


def x_axis(image, labels, tick_len=12, frac=0.35, ink_thr=110):
    """Calibrate the x axis from its ticks; `labels` are the printed labels, left to right.
    The axis is the longest dark horizontal line in the bottom part of the crop; ticks are short
    dark vertical runs touching it, above or below."""
    d = image[..., :3].max(axis=2) < ink_thr
    H = d.shape[0]
    best = None
    for r in range(int(H * (1 - frac)), H):
        rr = runs(d[r])
        if not rr:
            continue
        L = max(e - s for s, e in rr)
        if best is None or L > best[0]:
            best = (L, r)
    L, r = best
    rows = [q for q in range(max(0, r - 30), min(H, r + 30)) if any(e - s >= 0.9 * L for s, e in runs(d[q]))]
    r0, r1 = min(rows), max(rows)
    s, e = max(runs(d[r]), key=lambda t: t[1] - t[0])
    up = d[max(0, r0 - tick_len):r0, :].mean(axis=0) >= 0.8 if r0 - tick_len >= 0 else np.zeros(d.shape[1], bool)
    down = d[r1 + 1:min(H, r1 + 1 + tick_len), :].mean(axis=0) >= 0.8
    hit = up | down
    hit[:s + 20] = False  # the y axis itself
    hit[e - 20:] = False  # a box's right edge
    rr_ = runs(hit)
    wmed = np.median([b - a for a, b in rr_]) if rr_ else 0
    # a plotted line crossing the axis is much wider than a tick mark
    centres = [(a + b - 1) / 2 for a, b in rr_ if b - a <= 2 * wmed]
    lab = list(labels)
    if len(centres) != len(lab):
        raise RuntimeError(f"found {len(centres)} x ticks at columns {[round(c) for c in centres]}, "
                           f"expected {len(lab)} labels {lab}")
    used = [(c, float(v)) for c, v in zip(centres, lab) if v is not None]
    ax = Axis([c for c, _ in used], [v for _, v in used])
    ax.all_ticks = centres
    ax.row0, ax.row1, ax.left, ax.right = r0, r1, s, e
    return ax


def read_points(image, cfg):
    """Plotted markers (filled dots or open circles) of one colour, with error bars of the same colour.
    Each connected blob of the colour is one marker with its error bar. The marker is the longest run
    of consecutive rows whose horizontal extent is at least 60% of the blob's widest row (caps are
    only a few rows thick); its centre is the middle of that run and the mean column there. The
    error bar ends are the blob's top and bottom rows, if they reach beyond the marker; otherwise the
    bar is hidden inside the marker and reported as at most the marker.
    cfg: xlabels, ylabels, color (RGB), tol (colour distance), skip: [[xmin, xmax, ymin, ymax]] in
    data units for legend markers, min_area."""
    from scipy import ndimage
    xa = x_axis(image, cfg["xlabels"], frac=cfg.get("xfrac", 0.35))
    ya = y_axis(image, cfg["ylabels"], frac=cfg.get("yfrac", 0.35))
    col = np.array(cfg["color"], float)
    dist = np.sqrt(((image[..., :3].astype(float) - col) ** 2).sum(axis=2))
    m = (dist < cfg.get("tol", 90)) & saturated_mask(image, 60)  # coloured ink only, not grey text
    groups = []
    if cfg.get("at_ticks"):
        # points plotted on the x tick marks, cut into pieces by other ink drawn over them:
        # all pixels of the colour within a band around each tick column form one marker with its bar
        sp = np.median(np.diff(xa.all_ticks))
        rr_all, cc_all = np.nonzero(m)
        for tc in xa.all_ticks:
            sel = np.abs(cc_all - tc) <= 0.25 * sp
            groups.append((rr_all[sel], cc_all[sel]))
    else:
        lab, n = ndimage.label(m, structure=np.ones((3, 3)))
        for k in range(1, n + 1):
            groups.append(np.nonzero(lab == k))
    out = []
    for rr, cc in groups:
        if rr.size < cfg.get("min_area", 30):
            continue
        top, bot = rr.min(), rr.max()
        ext = np.zeros(bot - top + 1)
        for r in range(top, bot + 1):
            cs = cc[rr == r]
            ext[r - top] = cs.max() - cs.min() + 1 if cs.size else 0
        wide = ext >= 0.6 * ext.max()
        a, b = max(runs(wide), key=lambda t: t[1] - t[0])
        mr0, mr1 = top + a, top + b - 1
        cen_r = (mr0 + mr1) / 2
        sel = (rr >= mr0) & (rr <= mr1)
        cen_c = (cc[sel].min() + cc[sel].max()) / 2
        x, y = xa(cen_c), ya(cen_r)
        if any(s[0] <= x <= s[1] and s[2] <= y <= s[3] for s in cfg.get("skip", [])):
            continue
        half_px = 1.5
        unc = half_px * ya.per_px + ya.misfit_val
        rec = {"x": x, "y": y, "lo": y - unc, "hi": y + unc, "px": [cen_c, cen_r]}
        note = f"marker rows {mr0}-{mr1}, columns centre {cen_c:.1f}"
        if top < mr0 - 2 or bot > mr1 + 2:
            # cap rows: the thin run at each end of the blob
            def cap_centre(rows_iter):
                rows_ = list(rows_iter)
                t = 0
                for q in rows_:
                    if ext[q - top] >= 0.5 * ext.max():
                        t += 1
                    else:
                        break
                return rows_[0] + (t - 1) / 2 * (1 if rows_[1] > rows_[0] else -1) if t else rows_[0], max(t, 2)
            ct, tt = cap_centre(range(top, bot + 1)) if top < mr0 - 2 else (mr0, (mr1 - mr0) / 2)
            cb, tb = cap_centre(range(bot, top - 1, -1)) if bot > mr1 + 2 else (mr1, (mr1 - mr0) / 2)
            hi_, lo_ = ya(ct), ya(cb)
            if top >= mr0 - 2:
                note += "; upper end hidden in the marker: at most the marker's edge"
            if bot <= mr1 + 2:
                note += "; lower end hidden in the marker: at most the marker's edge"
            lo_, hi_ = min(lo_, hi_), max(lo_, hi_)
            w = (max(tt, tb) / 2 + 1) * ya.per_px + ya.misfit_val
            rec.update(bar_lo=lo_, bar_hi=hi_, bar_lo_outer=lo_ - w, bar_hi_outer=hi_ + w,
                       px_lo=ct, px_hi=cb)
            note += f"; error bar ends at rows {ct:.1f} and {cb:.1f}"
        else:
            yt, yb = ya(mr0), ya(mr1)
            rec.update(bar_lo=min(yt, yb), bar_hi=max(yt, yb), bar_lo_outer=min(yt, yb) - ya.misfit_val,
                       bar_hi_outer=max(yt, yb) + ya.misfit_val)
            note += "; error bar hidden inside the marker: reported as at most the marker"
        rec["note"] = note
        rec["_run"] = mr1 - mr0 + 1
        out.append(rec)
    # a marker partly hidden by other ink is found shorter than the others: its centre is then
    # uncertain by half the part not seen
    if out:
        full = float(np.median([r["_run"] for r in out]))
        for r in out:
            miss = max(0.0, full - r["_run"])
            if miss > 2:
                w = miss / 2 * ya.per_px
                r["lo"] -= w
                r["hi"] += w
                r["note"] += f"; marker seen over {r['_run']} of about {full:.0f} rows (partly hidden): interval widened"
            del r["_run"]
    out.sort(key=lambda r: r["x"])
    if cfg.get("snap"):
        # x positions are on a regular grid of the given step: report the grid value, keep the read one in the note
        st = cfg["snap"]
        for r in out:
            g = round(r["x"] / st) * st
            r["note"] += f"; x read as {r['x']:.1f}, on the {st:g} grid at {g:g}"
            r["x"] = g
    return out


def read_timeseries(image, at, cfg):
    """Grey open markers at given x positions, one series picked by its grey level.
    For each x in `at`: the column of x from the calibrated x axis, and the pixels of the series'
    grey range in a band around it. The marker is the longest run of consecutive rows whose extent
    is at least half the band's widest row; caps are only a few rows thick and the stem is thin.
    cfg["shape"] square: the centre is the middle of that run. triangle: the run is the triangle's
    wide lower part; its base is the run's bottom row and its width the triangle's base; the
    centre is taken half an equilateral height above the base.
    Error bars (cfg["error_bars"]): walking from the marker's top and bottom edges along the stem
    of the series' grey (dark) ink; the ends are the caps. The interval of the centre is half the
    marker edge's thickness plus the calibration misfit; a triangle's adds a quarter of its height."""
    xa = x_axis(image, cfg["xlabels"], ink_thr=cfg.get("axis_thr", 140))
    ya = y_axis_thr(image, cfg["ylabels"], cfg.get("axis_thr", 140))
    g = gray(image)
    im = image[..., :3].astype(int)
    neutral = (im.max(axis=2) - im.min(axis=2)) < 40
    lo_g, hi_g = cfg["grey"]
    m = (g >= lo_g) & (g < hi_g) & neutral
    if lo_g > 0:
        # the lighter series: drop the light halo around the darker series' ink
        from scipy import ndimage
        darker = ndimage.binary_dilation(g < lo_g, iterations=4)
        m &= ~darker
    band = cfg.get("band", 40)
    out = []
    for xv in at:
        xc = (xv - xa.b) / xa.a
        c0, c1 = int(xc - band), int(xc + band) + 1
        sub = m[:, c0:c1].copy()
        sub[:int(ya.top)] = False
        sub[int(xa.row0) - 3:] = False
        rows = np.flatnonzero(sub.any(axis=1))
        if rows.size == 0:
            out.append({"x": xv, "y": None, "note": "no ink of this series near this x"})
            continue
        ext = np.zeros(sub.shape[0])
        for r in rows:
            cs = np.flatnonzero(sub[r])
            ext[r] = cs.max() - cs.min() + 1
        wide = ext >= 0.5 * cfg["marker_px"]
        cand = [(a, b) for a, b in runs(wide) if b - a >= 0.3 * cfg["marker_px"]]
        if not cand:
            out.append({"x": xv, "y": None, "note": "no marker of this series found near this x"})
            continue
        a, b = max(cand, key=lambda t: t[1] - t[0])
        if cfg["shape"] == "square":
            cen = (a + b - 1) / 2
            extra = 0.0
        else:
            base = b - 1
            width = float(np.median(ext[max(a, b - 4):b]))
            h = 0.866 * width
            cen = base - h / 2
            extra = h / 2  # the base can be hidden under other ink (a zero line, the other series)
        cols = np.flatnonzero(sub[a:b].any(axis=0))
        ccen = c0 + (cols.min() + cols.max()) / 2
        y = ya(cen)
        unc = (2 + extra) * ya.per_px + ya.misfit_val
        rec = {"x": xv, "y": y, "lo": y - unc, "hi": y + unc, "px": [ccen, cen],
               "note": f"marker rows {a}-{b - 1}, centre row {cen:.1f}, column {ccen:.1f}"}
        if cfg.get("error_bars"):
            stem = m.copy()
            sc = int(round(ccen))
            up = _stem_end(stem, sc, a - 2, -1, gap=10)
            dn = _stem_end(stem, sc, b + 1, 1, gap=10)
            ends = []
            for e, name in ((up, "upper"), (dn, "lower")):
                if e is None:
                    ends.append(None)
                    rec["note"] += f"; {name} end hidden in the marker"
                else:
                    ends.append(e)
            if None not in ends:
                v_up, v_dn = ya(ends[0]), ya(ends[1])
                w = 3 * ya.per_px + ya.misfit_val
                rec.update(bar_lo=v_dn, bar_hi=v_up, bar_lo_outer=v_dn - w, bar_hi_outer=v_up + w,
                           px_lo=ends[0], px_hi=ends[1])
                rec["note"] += (f"; error bar ends at rows {ends[0]} and {ends[1]} "
                                f"(half-lengths {cen - ends[0]:.0f} and {ends[1] - cen:.0f} px)")
        out.append(rec)
    return out


def y_axis_thr(image, labels, thr):
    """y_axis with a lighter ink threshold (grey axes)."""
    global dark_mask
    keep = dark_mask
    try:
        dark_mask = lambda im, t=thr: im[..., :3].max(axis=2) < t  # noqa: E731
        return y_axis(image, labels)
    finally:
        dark_mask = keep


def _hlines(d, c0, c1, frac=0.9):
    """Horizontal dark lines spanning columns c0..c1: (row centre, thickness)."""
    seg = d[:, c0:c1]
    full = seg.mean(axis=1) >= frac
    return [((a + b - 1) / 2, b - a) for a, b in runs(full)]


def find_bar_groups(image, ax, zero_row, gap=20, min_w=20, reach=40, sat=80):
    """Column groups of coloured pixels right of the axis whose rows reach the zero line."""
    m = saturated_mask(image, sat)
    m[:, :ax.col1 + 3] = False
    top = int(min(ax.all_ticks)) - 5
    bot = int(max(ax.all_ticks)) + 5
    m[:top] = False
    m[bot:] = False
    # a bar column has colour near the zero line (labels and legends lie away from it)
    near = np.zeros(m.shape[1], bool)
    for c in range(m.shape[1]):
        zr = int(zero_row(c))
        near[c] = m[max(0, zr - reach):zr + reach, c].any()
    groups = []
    for a, b in runs(near, gap=gap):
        if b - a < min_w:
            continue
        zr = zero_row((a + b) / 2)
        # the bar's rows: the run of coloured rows (dots bridged) that reaches the zero line
        for s, e in runs(m[:, a:b].any(axis=1), gap=30):
            if s - reach <= zr <= e - 1 + reach:
                groups.append((a, b, s, e - 1))
                break
    return groups


def zero_line(image, ax):
    """The zero line: the long horizontal dark line nearest to the row of value 0.
    Returns a function column -> row (fitted along its length) and the tick row of 0."""
    d = dark_mask(image)
    r0 = ax.row(0.0)
    W = d.shape[1]
    cols, rows = [], []
    for c in range(ax.col1 + 5, W, 5):
        col = d[int(r0) - 25:int(r0) + 26, c]
        rr = runs(col)
        best = None
        for s, e in rr:
            if e - s > 20:
                continue
            cen = int(r0) - 25 + (s + e - 1) / 2
            if best is None or abs(cen - r0) < abs(best - r0):
                best = cen
        if best is not None:
            cols.append(c)
            rows.append(best)
    cols, rows = np.array(cols), np.array(rows)
    med = np.median(rows)
    keep = np.abs(rows - med) < 6
    p = np.polyfit(cols[keep], rows[keep], 1)
    return (lambda c: float(np.polyval(p, c))), r0


def _stem_end(d, col, start, step, maxlen=4000, gap=2):
    """Walk from row `start` in direction `step` along the dark vertical line within +-6 px of col,
    bridging gaps of up to `gap` rows."""
    H = d.shape[0]
    r = int(round(start))
    last = None
    miss = 0
    while 0 <= r < H and abs(r - start) < maxlen:
        win = d[r, max(0, col - 6):col + 7]
        if win.any():
            last = r
            miss = 0
        else:
            miss += 1
            if miss > gap:
                break
        r += step
    return last


def read_bars(image, cfg):
    """cfg: ylabels (top to bottom), keep: [(bar index left to right, x value)], error_bars: bool."""
    ax = y_axis(image, cfg["ylabels"], frac=cfg.get("axis_frac", 0.35))
    zfun, z0 = zero_line(image, ax)
    d = dark_mask(image)
    groups = find_bar_groups(image, ax, zfun, gap=cfg.get("gap", 20), sat=cfg.get("sat", 80))
    if len(groups) != cfg["n_bars"]:
        raise RuntimeError(f"found {len(groups)} bars at columns {[(a, b) for a, b, _, _ in groups]}, "
                           f"expected {cfg['n_bars']}")
    out = []
    for idx, xval in cfg["keep"]:
        a, b, rmin, rmax = groups[idx]
        cen = (a + b) / 2
        zr = zfun(cen)
        # the outline's horizontal edges across the inner 60% of the bar
        ia, ib = int(a + 0.2 * (b - a)), int(b - 0.2 * (b - a))
        lines = _hlines(d, ia, ib)
        lines = [(r, t) for r, t in lines if rmin - 60 <= r <= rmax + 60]
        if not lines:
            out.append({"x": xval, "y": None, "note": "no outline edge found"})
            continue
        edge, thick = max(lines, key=lambda rt: abs(rt[0] - zr))
        tilt = abs(zr - z0)
        y = ax(edge) - ax(zr) + 0.0  # value relative to the zero line under this bar
        y_axisval = ax(edge)
        half = (thick / 2 + 1) * ax.per_px
        unc = half + ax.misfit_val + abs(y - y_axisval)
        rec = {"x": xval, "y": y_axisval, "lo": y_axisval - unc, "hi": y_axisval + unc,
               "px": [cen, edge], "px_lo": edge - thick / 2, "px_hi": edge + thick / 2,
               "note": f"bar columns {a}-{b}; edge row {edge:.1f} (line {thick} px); "
                       f"zero line under bar at row {zr:.1f}, zero tick at {z0:.1f}; "
                       f"value against the local zero line {y:.4f}"
                       + "".join(f"; tick left out of the calibration at row {c:.0f} reads {v:.4f} on it"
                                 for c, v in ax.skipped)}
        if cfg.get("error_bars", True):
            step = -1 if edge < zr else 1
            # find the stem column near the centre just beyond the edge
            # the stem may start a few rows away from the edge: probe the first rows beyond it
            cols = np.array([], int)
            for k in range(4, 30):
                r_probe = int(edge + step * (thick + k))
                cols = np.flatnonzero(d[r_probe, int(cen) - 40:int(cen) + 41])
                if 0 < cols.size < 30:
                    break
                cols = np.array([], int)
            if cols.size:
                scol = int(cen) - 40 + int(np.median(cols))
                end = _stem_end(d, scol, r_probe, step)
                # cap thickness: rows of the cap around `end`
                capw = 0
                rr = end
                while 0 <= rr < d.shape[0] and d[rr, scol - 15:scol + 16].mean() > 0.8:
                    capw += 1
                    rr -= step
                cap_centre = end - step * (capw - 1) / 2 if capw else end
                v_end = ax(cap_centre)
                v_mirror = 2 * y_axisval - v_end
                lo_, hi_ = sorted([v_end, v_mirror])
                widen = ((capw or 4) / 2 + 1) * ax.per_px + ax.misfit_val
                rec.update(bar_lo=lo_, bar_hi=hi_, bar_lo_outer=lo_ - widen, bar_hi_outer=hi_ + widen)
                rec["note"] += f"; error bar end at row {cap_centre:.1f}, other end hidden in the bar: taken as the mirror"
            else:
                rec["note"] += "; no error bar stem found beyond the edge"
                r_other = int(zr - step * 12)
                cols = np.flatnonzero(d[r_other, int(cen) - 40:int(cen) + 41])
                if cols.size:
                    scol = int(cen) - 40 + int(np.median(cols))
                    end = _stem_end(d, scol, r_other, -step)
                    rec["note"] += (f"; an error bar is drawn on the other side of the zero line, ending at "
                                    f"{ax(end):.4f}: not used as this bar's interval")
        out.append(rec)
    return out


def read_bars_fill(image, cfg):
    """Filled bars standing on the zero line, possibly touching each other, with outlines of any
    colour. Bars are the runs of coloured columns along a row just above the zero line (an
    outline between touching bars breaks the run). A bar's top is the first row, going up its
    inner columns, that is no longer its fill; the outline above it (non-white, non-fill rows)
    gives the edge's centre and thickness. Error bars: a stem of ink (grey < 150) continuing
    above the edge near the bar's centre; its top (cap) is one end, the hidden lower end the mirror.
    cfg: ylabels (top to bottom), n_bars, keep [(bar index, x)], sat (saturation threshold)."""
    ax = y_axis(image, cfg["ylabels"], frac=cfg.get("axis_frac", 0.35))
    zfun, z0 = zero_line(image, ax)
    im = image[..., :3].astype(int)
    satm = (im.max(axis=2) - im.min(axis=2)) > cfg.get("sat", 40)
    ink = gray(image) < 150
    W = image.shape[1]
    off = cfg.get("probe", 12)
    row_cols = np.zeros(W, bool)
    for c in range(ax.col1 + 3, W):
        r = int(round(zfun(c))) - off
        row_cols[c] = satm[r - 2:r + 3, c].all()
    groups = [(a, b) for a, b in runs(row_cols) if b - a >= cfg.get("min_w", 30)]
    if len(groups) != cfg["n_bars"]:
        raise RuntimeError(f"found {len(groups)} bars at columns {groups}, expected {cfg['n_bars']}")
    out = []
    for idx, xval in cfg["keep"]:
        a, b = groups[idx]
        cen = (a + b) / 2
        zr = zfun(cen)
        tops = []
        for c in range(int(a + 0.25 * (b - a)), int(b - 0.25 * (b - a)) + 1):
            ref = im[int(zr) - off, c]
            r = int(zr) - off
            while r > 0 and satm[r, c] and np.abs(im[r, c] - ref).max() < 60:
                r -= 1
            tops.append(r)  # first row that is not this bar's fill
        top = float(np.median(tops))
        c = int(cen)
        t = 0
        r = int(top)
        while r > 0 and gray(image[r:r + 1, c - 3:c + 4]).mean() < 200 and t < 40:
            t += 1
            r -= 1
        t = max(t, 1)
        # the stem may run through the outline at the centre: measure the outline off-centre too
        c2 = int(a + 0.3 * (b - a))
        t2 = 0
        r = int(top)
        while r > 0 and gray(image[r:r + 1, c2 - 3:c2 + 4]).mean() < 200 and t2 < 40:
            t2 += 1
            r -= 1
        t2 = max(t2, 1)
        edge = top - (t2 - 1) / 2
        y = ax(edge)
        tilt = abs(ax(zr) - ax(z0))
        unc = (t2 / 2 + 1) * ax.per_px + ax.misfit_val + tilt
        rec = {"x": xval, "y": y, "lo": y - unc, "hi": y + unc, "px": [cen, edge],
               "px_lo": edge - t2 / 2, "px_hi": edge + t2 / 2,
               "note": f"bar columns {a}-{b}; fill top row {top:.1f}, outline {t2} px, edge row {edge:.1f}; "
                       f"zero line under bar at row {zr:.1f}, zero tick at {z0:.1f}"
                       + "".join(f"; tick left out of the calibration at row {cc:.0f} reads {v:.4f} on it"
                                 for cc, v in ax.skipped)}
        if cfg.get("error_bars", True):
            r_probe = int(top - t2 - 4)
            cols = np.flatnonzero(ink[r_probe, int(cen) - 40:int(cen) + 41])
            if cols.size and cols.size < 30:
                scol = int(cen) - 40 + int(np.median(cols))
                end = _stem_end(ink, scol, r_probe, -1)
                capw = 0
                rr = end
                while rr < image.shape[0] and ink[rr, scol - 12:scol + 13].mean() > 0.8:
                    capw += 1
                    rr += 1
                cap_centre = end + (capw - 1) / 2 if capw else end
                v_end = ax(cap_centre)
                v_mirror = 2 * y - v_end
                lo_, hi_ = sorted([v_end, v_mirror])
                widen = ((capw or 4) / 2 + 1) * ax.per_px + ax.misfit_val
                rec.update(bar_lo=lo_, bar_hi=hi_, bar_lo_outer=lo_ - widen, bar_hi_outer=hi_ + widen)
                rec["note"] += f"; error bar top at row {cap_centre:.1f}, lower end hidden in the bar: taken as the mirror"
            else:
                rec["note"] += "; no error bar stem found above the bar"
        out.append(rec)
    return out


def read_stacked(image, cfg):
    """Stacked proportion bars: the value is the top of the dark (saturated, not pastel) fill."""
    ax = y_axis(image, cfg["ylabels"], frac=cfg.get("axis_frac", 0.35))
    im = image[..., :3].astype(int)
    sat = (im.max(axis=2) - im.min(axis=2)) > 120
    sat[:, :ax.col1 + 3] = False
    sat[:int(min(ax.all_ticks)) - 5] = False
    sat[int(max(ax.all_ticks)) + 5:] = False
    groups = [(a, b) for a, b in runs(sat.any(axis=0), gap=10) if b - a >= 20]
    if len(groups) != cfg["n_bars"]:
        raise RuntimeError(f"found {len(groups)} dark fills at {groups}, expected {cfg['n_bars']}")
    d = dark_mask(image, 80)
    out = []
    for (a, b), xval in zip(groups, cfg["xs"]):
        ia, ib = int(a + 0.25 * (b - a)), int(b - 0.25 * (b - a))
        rows = np.flatnonzero(sat[:, ia:ib].mean(axis=1) > 0.9)
        top_fill = rows.min()
        # a black boundary line may sit just above the fill
        lines = [(r, t) for r, t in _hlines(d, ia, ib) if abs(r - top_fill) < 20]
        if lines:
            edge, thick = min(lines, key=lambda rt: abs(rt[0] - top_fill))
        else:
            edge, thick = top_fill - 0.5, 1
        y = ax(edge)
        unc = (thick / 2 + 1) * ax.per_px + ax.misfit_val
        out.append({"x": xval, "y": y, "lo": y - unc, "hi": y + unc, "px": [(a + b) / 2, edge],
                    "note": f"dark fill columns {a}-{b}, top at row {edge:.1f}"})
    return out


def read_boxes(image, cfg):
    """Notched box plots: median at the notch waist (narrowest row of the box)."""
    ax = y_axis(image, cfg["ylabels"], frac=cfg.get("axis_frac", 0.35))
    m = saturated_mask(image, cfg.get("sat", 80))
    m[:, :ax.col1 + 3] = False
    m[:int(ax.top)] = False
    m[int(max(ax.all_ticks)) + 5:] = False
    groups = [(a, b) for a, b in runs(m.any(axis=0), gap=5) if b - a >= 30]
    if len(groups) != cfg["n_boxes"]:
        raise RuntimeError(f"found {len(groups)} boxes at {groups}, expected {cfg['n_boxes']}")
    out = []
    for (a, b), xval in zip(groups, cfg["xs"]):
        sub = m[:, a:b]
        rows = np.flatnonzero(sub.any(axis=1))
        rows = rows[rows < max(ax.all_ticks) + 5]
        top, bot = rows.min(), rows.max()
        widths = np.array([sub[r].sum() for r in range(top, bot + 1)], float)
        inner = slice(int(0.15 * len(widths)), int(0.85 * len(widths)) + 1)
        w = widths[inner]
        wmin = w.min()
        waist = np.flatnonzero(w <= wmin + 2) + top + inner.start
        med_row = (waist.min() + waist.max()) / 2
        half = (waist.max() - waist.min()) / 2 + 2
        y = ax(med_row)
        unc = half * ax.per_px + ax.misfit_val
        out.append({"x": xval, "y": y, "lo": y - unc, "hi": y + unc, "px": [(a + b) / 2, med_row],
                    "px_lo": med_row - half, "px_hi": med_row + half,
                    "note": f"box columns {a}-{b}; notch waist rows {waist.min()}-{waist.max()}; "
                            f"quartiles read at rows {top} and {bot}: {ax(bot):.3f} and {ax(top):.3f}"})
    return out
