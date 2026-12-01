"""Shared reading code for the model panels of Oria et al. 2017 (Fig. 2c, e, g; Fig. 3c, e, g, i).

Each reading file (figures/<id>.py) holds a CONFIG and calls read_panel(image, at, CONFIG). Everything is
found in the image; what is typed in is the printed tick labels, the series colour, the marker kind and
whether a line is solid or dashed.

Calibration
- y axis: the leftmost long dark vertical line (its extent joins dark runs interrupted where a coloured
  line crosses it). Ticks are dark stubs just left of it, matched bottom-up to CONFIG['ylabels']
  (None for an unlabelled tick) and fitted by a line; misfit = RMS residual (px).
- x axis: the row with the most dark pixels in the lower half (the axis line). Ticks are dark stubs just
  below it, matched left to right to CONFIG['xlabels'] (None for an unlabelled tick; extra ticks to the
  right, e.g. 'Glass', are dropped with CONFIG['xticks_used']), fitted on log10.
Markers (filled or open circles of the series colour)
- r: the marker radius, from the distance transform of the series mask (filled: of the mask; open: of the
  mask with holes filled): the 90th percentile of the local maxima above max(12 px, 1.2 line widths).
- at each x: centres within r/2 of the x column; filled: disk score T + 0.5 O - 3 W (T series colour,
  O any other ink, W white) with at least 35% of the disk and half of the inner disk T, its centre at
  least r right of the y axis (the lines start on the axis); open: a ring (0.65r-1.05r) at least
  40% T (the black rings are thin) with the inner disk (0.45r) at most 45% T (a line may cross it). The best score wins; its interval
  is the rows where the score stays within 0.03 of the best, plus 1 px and twice the y misfit.
- error bars: along the centre column (+-2 px) up and down from the marker edge through T (gaps of 2 rows
  allowed where O covers it). The end is the centre of the cap (rows where the T run is at least 2.5 stem
  widths wide, the stem measured halfway along the bar) or half a line width inside the last T row. A bar
  that runs into another marker of its colour (a run wider than 0.9 r for more than 1.6 line widths) is
  hidden there. A bar that never leaves the marker is reported as at most the marker edge; a hidden end is
  the mirror of the other; when both ends are found but one is shorter than 0.6 of the other, it ran into
  other ink and is replaced by the mirror of the longer (SEM bars are drawn symmetric). The outer interval
  adds 1.5 px and twice the y misfit.
Lines
- the series mask inside the plot box, minus CONFIG['exclude'] boxes (legends, in data units), minus a
  box (r + 5 px either side, from 14 px above the upper bar end to 14 px below the lower) around every marker of every series read at the same x values
  (markers sit on the line at the gels; the line is interpolated across them).
- per column, the centres of runs no thicker than 5 line widths (steep stretches give thick runs); runs are linked column to column
  into tracks (within 8 px, gaps up to 40 columns). Solid lines: the track with the most columns near x.
  Dashed lines: the dashes are the connected pieces of the mask at most 120 columns wide (the solid line
  is longer); the value at x is a quadratic fitted to the dash pixels within the window when dashes lie
  on both sides of x (within 15 px), refitted up to three times without points more than 3 line widths
  off the fit (short pieces of the solid line between markers). Where there are none (the dashes merge with the solid line), the
  tracks are used: with two tracks, the one with the lower column coverage; with one, the lines coincide
  there (noted); the interval then spans every track near x (both lines).
- the value at x: a quadratic in column fitted to the track's points within +-W columns (W = band + 35);
  the interval spans the fit +- (half line width + 2 misfit) and the track's rows within +-(band + 10)
  columns of x (so steep stretches get wide intervals).
"""
import numpy as np
from scipy import ndimage as ndi
from scipy.signal import fftconvolve


def _f(img):
    return np.asarray(img)[..., :3].astype(float)


def dark(img):
    f = _f(img)
    return (f.max(2) < 110) & (f.max(2) - f.min(2) < 60)


def colour_mask(img, name):
    f = _f(img)
    r, g, b = f[..., 0], f[..., 1], f[..., 2]
    if name == "red":
        return (r > 150) & (g < 110) & (b < 110)
    if name == "blue":
        return (b > 150) & (r < 110) & (g < 110)
    if name == "black":
        return dark(img)
    raise ValueError(name)


def white(img):
    f = _f(img)
    return f.min(2) > 200


def _runs(v):
    m = np.concatenate([[0], np.asarray(v, int), [0]])
    d = np.diff(m)
    return list(zip(np.flatnonzero(d == 1), np.flatnonzero(d == -1) - 1))


def _centres(idx, gap=2):
    out = []
    for i in idx:
        if out and i - out[-1][-1] <= gap:
            out[-1].append(i)
        else:
            out.append([i])
    return [float(np.mean(g)) for g in out]


class Axis:
    def __init__(self, pos, labels, scale):
        self.scale = scale
        pairs = [(p, l) for p, l in zip(pos, labels) if l is not None]
        self.pos = np.array([p for p, _ in pairs], float)
        t = np.array([self._t(l) for _, l in pairs])
        self.a, self.b = np.polyfit(t, self.pos, 1)
        res = self.pos - np.polyval([self.a, self.b], t)
        self.misfit = float(np.sqrt(np.mean(res ** 2))) if len(pairs) > 2 else 0.5

    def _t(self, v):
        return np.log10(v) if self.scale == "log10" else float(v)

    def px(self, v):
        return float(self.a * self._t(v) + self.b)

    def value(self, p):
        t = (p - self.b) / self.a
        return float(10 ** t if self.scale == "log10" else t)


def calibrate(img, cfg):
    dk = dark(img)
    h, w = dk.shape
    best = np.zeros(w, int)
    for c in range(w // 2):
        rs = _runs(dk[:, c])
        if rs:
            best[c] = max(b - a + 1 for a, b in rs)
    cols = np.flatnonzero(best >= 0.25 * h)
    c0 = int(cols[0])
    c1 = c0
    while c1 + 1 < w and best[c1 + 1] >= 0.25 * h:
        c1 += 1
    cc = (c0 + c1) // 2
    rs = [r for r in _runs(dk[:, cc]) if r[1] - r[0] >= 15]
    r0, r1 = max(rs, key=lambda r: r[1] - r[0])
    changed = True
    while changed:
        changed = False
        for a, b in rs:
            if (a <= r1 + 80 and b > r1) or (b >= r0 - 80 and a < r0):
                r0, r1 = min(r0, a), max(r1, b)
                changed = True
    # x axis row: most dark pixels right of the y axis, in the lower half
    cov = dk[h // 3:, c1 + 2:].sum(1)
    xr = int(np.argmax(cov)) + h // 3
    rows = [r for r in range(xr - 12, xr + 13) if dk[r, c1 + 2:].sum() > 0.6 * cov.max()]
    xt, xb = min(rows), max(rows)
    p0, p1 = cfg.get("probe", (6, 18))
    band = dk[:, max(0, c0 - p1):c0 - p0]
    yrows = [r for r in np.flatnonzero(band.mean(1) >= 0.8) if r0 - 8 <= r <= xb + 8]
    ty = _centres(yrows)
    ylabels = cfg["ylabels"]
    if len(ty) != len(ylabels):
        raise RuntimeError(f"y axis: {len(ty)} ticks for {len(ylabels)} labels: {[round(v) for v in ty]}")
    ycal = Axis(sorted(ty, reverse=True), ylabels, cfg.get("yscale", "linear"))
    below = dk[xb + p0:xb + p1, :].mean(0) >= 0.8
    tx = [c for c in _centres(np.flatnonzero(below)) if c >= c0 - 6]
    n_used = cfg.get("xticks_used", len(cfg["xlabels"]))
    if len(tx) < n_used:
        raise RuntimeError(f"x axis: {len(tx)} ticks for {n_used} labels: {[round(v) for v in tx]}")
    tx = tx[:n_used]
    xcal = Axis(tx, cfg["xlabels"][:n_used], "log10")
    return {"x": xcal, "y": ycal, "box": (c1 + 4, r0 + 2, w - 1, xt - 4), "ticks_x": tx, "ticks_y": ty}


def line_width(mask):
    widths = []
    for c in range(0, mask.shape[1], 7):
        widths += [b - a + 1 for a, b in _runs(mask[:, c])]
    widths = [x for x in widths if x <= 30]
    return float(np.median(widths)) if widths else 3.0


def _disk(r):
    y, x = np.mgrid[-int(r) - 1:int(r) + 2, -int(r) - 1:int(r) + 2]
    return (x * x + y * y <= r * r).astype(float)


def _ring(r, a, b):
    y, x = np.mgrid[-int(r) - 1:int(r) + 2, -int(r) - 1:int(r) + 2]
    d2 = x * x + y * y
    return ((d2 >= (a * r) ** 2) & (d2 <= (b * r) ** 2)).astype(float)


def marker_radius(mask, lw, kind):
    m = ndi.binary_fill_holes(mask) if kind == "open" else mask
    dt = ndi.distance_transform_edt(m)
    mx = (dt == ndi.maximum_filter(dt, size=9)) & (dt > max(12.0, 1.2 * lw))
    vals = dt[mx]
    if vals.size == 0:
        return None
    return float(np.percentile(vals, 90))


def _conv(m, k):
    return fftconvolve(m.astype(float), k, mode="same") / k.sum()


def find_marker(img, cal, T, x, kind, r, lw):
    """Centre (col, row, row_lo, row_hi) of the marker of mask T at value x, or None."""
    h, w = T.shape
    px = cal["x"].px(x)
    c0, c1 = int(max(0, px - 3 * r)), int(min(w, px + 3 * r))
    bx0, by0, bx1, by1 = cal["box"]
    sub = slice(max(0, by0 - int(2 * r)), by1 + int(r)), slice(c0, c1)
    Ts = T[sub]
    ink = ~white(img)[sub]
    Os = ink & ~Ts
    Ws = ~ink
    if kind == "filled":
        k = _disk(r)
        score = _conv(Ts, k) + 0.5 * _conv(Os, k) - 3 * _conv(Ws, k)
        ok = (_conv(Ts, _disk(0.5 * r)) >= 0.5) & (_conv(Ts, k) >= 0.35)
    else:
        kr = _ring(r, 0.65, 1.05)
        ki = _disk(0.45 * r)
        ringT = _conv(Ts, kr)
        inT = _conv(Ts, ki)
        score = ringT + 0.5 * _conv(Os, kr) - 3 * _conv(Ws, kr) - inT
        ok = (ringT >= 0.4) & (inT <= 0.45)
    cols = np.arange(c0, c1)
    ok &= ((np.abs(cols - px) <= max(0.5 * r, 6)) & (cols >= bx0 + r))[None, :]
    if not ok.any():
        return None
    s = np.where(ok, score, -np.inf)
    i, j = np.unravel_index(int(np.argmax(s)), s.shape)
    best = s[i, j]
    good = np.flatnonzero(s[:, j] >= best - 0.03)
    off = sub[0].start
    return (j + c0, i + off, good.min() + off, good.max() + off)


def _bar(T, O, cx, cy, r, lw, direction):
    """Row of the bar end (cap centre) going up (-1) or down (+1) from the marker edge, and whether the
    bar leaves the marker."""
    h = T.shape[0]
    cx = int(round(cx))
    row = int(round(cy + direction * (r + 1)))
    last = None
    gap = 0
    wide = 0
    while 0 <= row < h:
        seg = T[row, cx - 2:cx + 3].any()
        if seg:
            # a run much wider than the stem for more than a cap's thickness: another marker
            runs = [(a, b) for a, b in _runs(T[row, max(0, cx - 60):cx + 61]) if a <= 60 <= b]
            wide = wide + 1 if runs and runs[0][1] - runs[0][0] + 1 > 0.9 * r else 0
            if wide > 1.6 * lw + 2:
                return None, None   # hidden by another marker
            last = row
            gap = 0
        elif O[row, cx - 2:cx + 3].any() and gap < 2:
            gap += 1
        else:
            break
        row += direction
    if last is None or abs(last - cy) < r + 3:
        return None, False
    mid = int(round((cy + direction * (r + 1) + last) / 2))
    stem = max(1.0, float(sum(T[mid, cx - 6:cx + 7])))
    cap = []
    rr = last
    for _ in range(int(4 * lw) + 3):
        runs = [b - a + 1 for a, b in _runs(T[rr, max(0, cx - 40):cx + 41])]
        if runs and max(runs) >= 2.5 * stem:
            cap.append(rr)
        elif cap:
            break
        rr -= direction
    if cap:
        return float(np.mean(cap)), True
    return last - direction * 0.5 * lw, True


def read_markers(img, cal, T, at, kind, lw, r):
    ys = cal["y"]
    O = ~white(img) & ~T
    out = []
    for x in at:
        m = find_marker(img, cal, T, x, kind, r, lw)
        if m is None:
            out.append({"x": x, "y": None, "note": "no marker of this series found at this x"})
            continue
        cx, cy, lo_r, hi_r = m
        pad = 1 + 2 * ys.misfit
        d = {"x": x, "y": ys.value(cy), "lo": ys.value(hi_r + pad), "hi": ys.value(lo_r - pad),
             "px": [float(cx), float(cy)], "note": f"{kind} marker, r = {r:.1f} px"}
        up, up_ok = _bar(T, O, cx, cy, r, lw, -1)
        dn, dn_ok = _bar(T, O, cx, cy, r, lw, +1)
        e = 1.5 + 2 * ys.misfit
        notes = []
        if up_ok and dn_ok:
            lu, ld = cy - up, dn - cy
            if min(lu, ld) < 0.6 * max(lu, ld):
                # SEM bars are drawn symmetric: the shorter end ran into other ink or a line
                if lu > ld:
                    dn = cy + lu
                    notes.append("lower end short (other ink): mirror of the upper")
                else:
                    up = cy - ld
                    notes.append("upper end short (other ink): mirror of the lower")
        if up_ok is None and dn_ok:
            up = cy - (dn - cy)
            up_ok = True
            notes.append("upper bar runs into another marker: mirror of the lower")
        if not up_ok:
            up = cy - r
            notes.append("upper bar within the marker: at most the marker edge")
        if not dn_ok:
            if up_ok:
                dn = cy + (cy - up)
                notes.append("lower bar hidden: mirror of the upper")
            else:
                dn = cy + r
                notes.append("lower bar within the marker: at most the marker edge")
        d.update({"bar_hi": ys.value(up), "bar_lo": ys.value(dn), "bar_hi_outer": ys.value(up - e),
                  "bar_lo_outer": ys.value(dn + e), "px_lo": float(up), "px_hi": float(dn)})
        if notes:
            d["note"] += "; " + "; ".join(notes)
        out.append(d)
    return out


def _tracks(points, link=8, gap=40):
    """points: list of (col, row) sorted by col; returns list of tracks (lists of points)."""
    tracks = []
    for c, y in points:
        bestk, bestd = None, None
        for k, t in enumerate(tracks):
            lc, ly = t[-1]
            slope = 0.0
            if len(t) >= 6 and t[-1][0] - t[-6][0] > 0:
                slope = (t[-1][1] - t[-6][1]) / (t[-1][0] - t[-6][0])
            pred = ly + slope * (c - lc)
            if 0 < c - lc <= gap and abs(y - pred) <= link + 0.5 * (c - lc):
                d = abs(y - pred)
                if bestd is None or d < bestd:
                    bestk, bestd = k, d
        if bestk is None:
            tracks.append([(c, y)])
        else:
            tracks[bestk].append((c, y))
    return tracks


def read_line(img, cal, T, at, style, lw, bands, exclude_px, W_extra=35, dash_max=120):
    xs, ys = cal["x"], cal["y"]
    bx0, by0, bx1, by1 = cal["box"]
    M = np.zeros_like(T)
    M[by0:by1, bx0:bx1] = T[by0:by1, bx0:bx1]
    for (a, b, c, d) in exclude_px:
        M[max(0, int(b)):max(0, int(d)), max(0, int(a)):max(0, int(c))] = False
    keep = np.ones(M.shape[1], bool)
    half = 0
    for (c, hw, top, bot) in bands:
        # the marker, its error bar and caps: columns c +- hw, rows top..bot
        M[max(0, int(top)):int(bot) + 1, max(0, int(c - hw)):int(c + hw) + 1] = False
        half = max(half, hw)
    Md = None
    if style == "dashed":
        # dashes are short pieces; the solid line (and its pieces between markers) are long
        lab, n = ndi.label(M, structure=np.ones((3, 3)))
        short = np.zeros(n + 1, bool)
        for i, s_ in enumerate(ndi.find_objects(lab), 1):
            if s_ is not None and (s_[1].stop - s_[1].start) <= dash_max:
                short[i] = True
        Md = short[lab] & M
    out = []
    for x in at:
        px = xs.px(x)
        W = int(half + W_extra)

        def points(mask):
            pp = []
            for c in range(max(bx0, int(px - W)), min(bx1, int(px + W) + 1)):
                if not keep[c]:
                    continue
                for a, b in _runs(mask[:, c]):
                    if b - a + 1 <= 5 * lw:
                        pp.append((c, (a + b) / 2.0))
            return pp
        pts = points(M)
        if Md is not None:
            pd = points(Md)
            dc = [c for c, _ in pd]
            if len(pd) >= 6 and min(dc) <= px + 15 and max(dc) >= px - 15:
                cs_ = np.array(dc, float)
                rs_ = np.array([y for _, y in pd], float)
                deg_ = 2 if len(set(dc)) >= 10 else 1
                p = np.polyfit(cs_ - px, rs_, deg_)
                for _ in range(3):
                    # pieces of the solid line between markers are short too: drop the outliers
                    inl = np.abs(rs_ - np.polyval(p, cs_ - px)) <= 3 * lw
                    if inl.sum() < 6 or inl.all():
                        break
                    cs_, rs_ = cs_[inl], rs_[inl]
                    p = np.polyfit(cs_ - px, rs_, deg_ if len(set(cs_)) >= 10 else 1)
                yc = float(np.polyval(p, 0.0))
                near = np.abs(cs_ - px) <= half + 10
                pad = 0.5 * lw + 2 * ys.misfit
                lo_r = min(yc, rs_[near].min() if near.any() else yc) - pad
                hi_r = max(yc, rs_[near].max() if near.any() else yc) + pad
                out.append({"x": x, "y": ys.value(yc), "lo": ys.value(hi_r), "hi": ys.value(lo_r),
                            "px": [float(px), yc], "px_lo": float(lo_r), "px_hi": float(hi_r),
                            "note": "dashed line, from its dashes"})
                continue
        tr = [t for t in _tracks(pts, gap=int(2 * half + 30)) if len(t) >= 4]
        # tracks that pass x: they have points on both sides within W, or near it
        def span_ok(t):
            cs = [c for c, _ in t]
            return min(cs) <= px + 2 * half + 30 and max(cs) >= px - 2 * half - 30
        tr = [t for t in tr if span_ok(t)]
        note = f"{style} line"
        if not tr:
            out.append({"x": x, "y": None, "note": "no line of this series passes here"})
            continue
        def coverage(t):
            cs = [c for c, _ in t]
            n_keep = keep[min(cs):max(cs) + 1].sum()
            return len(set(cs)) / max(1, n_keep)
        tr.sort(key=lambda t: (-len(t)))
        if style == "solid":
            t = list(max(tr, key=len))
            # a marker drawn on the line splits it: join pieces lying wholly to one side that continue it
            for o in sorted(tr, key=len, reverse=True):
                if o is tr[0] or not o:
                    continue
                tc = [c for c, _ in t]
                oc = [c for c, _ in o]
                if min(oc) > max(tc) and min(oc) - max(tc) <= 2 * half + 40:
                    if abs(o[0][1] - t[-1][1]) <= 30 + 1.5 * (min(oc) - max(tc)):
                        t = t + list(o)
                elif max(oc) < min(tc) and min(tc) - max(oc) <= 2 * half + 40:
                    if abs(o[-1][1] - t[0][1]) <= 30 + 1.5 * (min(tc) - max(oc)):
                        t = list(o) + t
        else:
            if len(tr) >= 2:
                t = min(tr[:2], key=coverage)
            else:
                t = tr[0]
                note += " (coincides with the other line here: one track only)"
        cs = np.array([c for c, _ in t], float)
        rs = np.array([y for _, y in t], float)
        deg = 2 if len(set(cs)) >= 8 else 1
        p = np.polyfit(cs - px, rs, deg)
        yc = float(np.polyval(p, 0.0))
        near = np.abs(cs - px) <= half + 10
        pad = 0.5 * lw + 2 * ys.misfit
        lo_r, hi_r = yc - pad, yc + pad
        if near.any():
            lo_r = min(lo_r, rs[near].min() - pad)
            hi_r = max(hi_r, rs[near].max() + pad)
        if style != "solid":
            # no separate dashes here: the two lines run close; the interval spans every track near x
            note += "; no separate dashes near x: interval spans both lines"
            for o in tr:
                oc = np.array([c for c, _ in o], float)
                orr = np.array([y for _, y in o], float)
                nr = np.abs(oc - px) <= half + 10
                if nr.any():
                    lo_r = min(lo_r, orr[nr].min() - pad)
                    hi_r = max(hi_r, orr[nr].max() + pad)
        if cs.min() > px + 25 or cs.max() < px - 25:
            out.append({"x": x, "y": None, "note": "the line ends before this x"})
            continue
        if cs.min() > px or cs.max() < px:
            note += "; extrapolated from one side"
            lo_r -= 2 * lw
            hi_r += 2 * lw
        out.append({"x": x, "y": ys.value(yc), "lo": ys.value(hi_r), "hi": ys.value(lo_r),
                    "px": [float(px), yc], "px_lo": float(lo_r), "px_hi": float(hi_r), "note": note})
    return out


def read_panel(image, at, cfg):
    """cfg: ylabels, xlabels, xticks_used, series {'colour','what': 'line'|'filled'|'open', 'style'},
    markers: list of (colour, kind) of every marker series in the panel (for the bands),
    exclude: boxes in data units (x0, x1, y0, y1) to leave out of line reading (legends)."""
    img = np.asarray(image)[..., :3]
    cal = calibrate(img, cfg)
    at = [float(a) for a in at]
    s = cfg["series"]
    T = colour_mask(img, s["colour"])
    bx0, by0, bx1, by1 = cal["box"]
    inside = np.zeros_like(T)
    inside[by0:by1, bx0:bx1] = True
    lw = line_width(T & inside)
    if s["what"] in ("filled", "open"):
        Tm = T & inside
        r = cfg.get("r") or marker_radius(Tm, lw, s["what"])
        return read_markers(img, cal, Tm, at, s["what"], lw, r)
    bands = []
    for colour, kind in cfg.get("markers", []):
        Tm = colour_mask(img, colour) & inside
        lwm = line_width(Tm)
        r = marker_radius(Tm, lwm, kind)
        if r is None:
            continue
        for x in cfg.get("marker_at", at):
            m = find_marker(img, cal, Tm, float(x), kind, r, lwm)
            if m is not None:
                O = ~white(img) & ~Tm
                up, ok_u = _bar(Tm, O, m[0], m[1], r, lwm, -1)
                dn, ok_d = _bar(Tm, O, m[0], m[1], r, lwm, +1)
                top = min(up if ok_u else m[1] - r, m[1] - r) - 14
                bot = max(dn if ok_d else m[1] + r, m[1] + r) + 14
                bands.append((m[0], r + 5, top, bot))
    ex = []
    for (x0, x1, y0, y1) in cfg.get("exclude", []):
        ex.append((cal["x"].px(x0), cal["y"].px(y1), cal["x"].px(x1), cal["y"].px(y0)))
    return read_line(img, cal, T, at, s.get("style", "solid"), lw, bands, ex)
