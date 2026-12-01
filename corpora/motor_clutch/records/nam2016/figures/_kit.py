"""Shared reading code for the figures of nam2016 (adapted from the reading kit written for
chaudhuri2015, curves and markers only). Everything a reading returns comes from the rendered crop:

- axes: the axis lines are the long straight runs of grey/black ink; tick marks are the short
  runs perpendicular to them. The printed labels are matched to the ticks in order (the reading
  file lists the value of every tick). A straight line (or a straight line in log10) is fitted and
  its largest residual, in pixels, is the calibration misfit carried into every interval.
- curves: each pixel is assigned to the nearest of the panel's line colours (sampled from the
  crop); a curve is traced column by column from a seed, keeping the run of its colour nearest the
  previous centre, so labels and other curves are not taken for it. Dashed lines are traced across
  their gaps; a value in a gap is interpolated between the dashes on either side.
- markers: the marker colour mask is hole-filled and opened so thin lines vanish; markers are the
  remaining blobs. An open marker (a square outline) is filled by the hole filling.
"""

from __future__ import annotations

import numpy as np
from scipy import ndimage as ndi


def runs(idx):
    idx = np.asarray(idx)
    if len(idx) == 0:
        return []
    cuts = np.nonzero(np.diff(idx) > 1)[0] + 1
    return [(int(g[0]), int(g[-1])) for g in np.split(idx, cuts)]


def dark(img, thr=120.0, max_sat=70.0):
    f = img.astype(float)
    sat = f.max(axis=2) - f.min(axis=2)
    return (f.mean(axis=2) < thr) & (sat < max_sat)


def near(img, rgb, tol):
    d = np.sqrt(((img.astype(float) - np.array(rgb, float)) ** 2).sum(axis=2))
    return d < tol


def longest_run(v):
    if not v.any():
        return 0, -1, -1
    p = np.concatenate([[0], v.astype(np.int8), [0]])
    d = np.diff(p)
    s, e = np.nonzero(d == 1)[0], np.nonzero(d == -1)[0]
    k = int(np.argmax(e - s))
    return int(e[k] - s[k]), int(s[k]), int(e[k] - 1)


def hlines(mask, min_len, rows=None):
    H = mask.shape[0]
    rows = range(H) if rows is None else rows
    hit = {}
    for r in rows:
        n, a, b = longest_run(mask[r])
        if n >= min_len:
            hit[r] = (a, b)
    out = []
    for r0, r1 in runs(sorted(hit)):
        c0 = int(np.median([hit[r][0] for r in range(r0, r1 + 1)]))
        c1 = int(np.median([hit[r][1] for r in range(r0, r1 + 1)]))
        out.append((r0, r1, c0, c1))
    return out


def vlines(mask, min_len, cols=None):
    out = hlines(mask.T, min_len, cols)
    return [(c0, c1, r0, r1) for (c0, c1, r0, r1) in out]


def _perp_ticks(mask, band, span, side, min_len, max_len, max_thick, gap0=3):
    r0, r1 = band
    H = mask.shape[0]
    lens = {}
    for c in range(max(span[0], 0), min(span[1] + 1, mask.shape[1])):
        if side == "below":
            col = mask[r1 + 1:min(r1 + 1 + max_len + 5, H), c]
        else:
            col = mask[max(r0 - max_len - 5, 0):r0, c][::-1]
        k = 0
        while k < gap0 and k < len(col) and not col[k]:
            k += 1
        n = 0
        while k + n < len(col) and col[k + n]:
            n += 1
        if min_len <= n <= max_len:
            lens[c] = n
    out = []
    for a, b in runs(sorted(lens)):
        if b - a + 1 <= max_thick:
            out.append(((a + b) / 2.0, max(lens[c] for c in range(a, b + 1))))
    return out


def ticks_x(mask, xband, span, side="below", min_len=12, max_len=120, max_thick=40):
    return _perp_ticks(mask, xband, span, side, min_len, max_len, max_thick)


def ticks_y(mask, yband, span, side="left", min_len=12, max_len=120, max_thick=40, gap0=3):
    s = {"left": "above", "right": "below"}[side]
    return _perp_ticks(mask.T, yband, span, s, min_len, max_len, max_thick, gap0)


class Axis:
    """A fitted axis: pixel <-> value, linear or log10."""

    def __init__(self, px, values, log=False, what=""):
        px = np.asarray(px, float)
        v = np.log10(np.asarray(values, float)) if log else np.asarray(values, float)
        if len(px) != len(v) or len(px) < 2:
            raise ValueError(f"axis {what}: {len(px)} marks found for {len(v)} labels: {list(np.round(px, 1))}")
        self.log = log
        self.slope, self.icpt = np.polyfit(v, px, 1)
        self.misfit = float(np.max(np.abs(np.polyval([self.slope, self.icpt], v) - px))) if len(px) > 2 else 0.0
        self.px, self.values = px, list(values)

    def to_px(self, value):
        u = np.log10(value) if self.log else value
        return self.icpt + self.slope * u

    def to_val(self, p):
        u = (p - self.icpt) / self.slope
        return 10 ** u if self.log else u


def frame(ink, min_frac=0.3, vfrac=0.1):
    """The y-axis line (leftmost long vertical) and x-axis line (lowest long horizontal).
    A data line drawn over the y axis (a creep curve's instantaneous jump at t = 0) hides most of
    the black axis line, so a shorter vertical run is accepted (vfrac of the height) and the axis is
    taken to run down to the x-axis line."""
    H, W = ink.shape
    hs = hlines(ink, int(min_frac * W))
    if not hs:
        raise ValueError("x-axis line not found")
    xl = max(hs, key=lambda h: h[1])
    # the y axis continues below the x-axis line as the tick at x = 0: its columns are the leftmost
    # tick under the x axis (the axis itself above may be covered by a coloured data line)
    r0x, r1x, c0x, c1x = xl
    below = ink[r1x + 1:min(r1x + 120, H), :]
    prof = below[:40].all(axis=0) if below.shape[0] >= 40 else np.zeros(W, bool)   # a tick, not a label digit
    cand = [(a, b) for a, b in runs(np.nonzero(prof)[0]) if c0x - 60 <= a <= c1x and b - a + 1 <= 40]
    if not cand:
        raise ValueError("y-axis line not found")
    c0, c1 = cand[0]
    yl = (c0, c1, 0, xl[1])
    return yl, xl


def y_axis(ink, yl, values, side="left", min_len=12, max_len=120, log=False, major=0.0, gap0=3):
    c0, c1, r0, r1 = yl
    t = ticks_y(ink, (c0, c1), (r0 - 15, r1 + 15), side=side, min_len=min_len, max_len=max_len, gap0=gap0)
    if major and t:
        t = [x for x in t if x[1] >= major * max(n for _, n in t)]
    rows = sorted([p for p, _ in t], reverse=True)       # bottom to top
    return Axis(rows, values, log=log, what=f"y ticks {[round(r) for r in rows]}")


def x_axis(ink, xl, values, side="below", min_len=12, max_len=120, log=False, major=0.0):
    """major: keep only ticks at least this fraction of the longest (major ticks of a log axis)."""
    r0, r1, c0, c1 = xl
    t = ticks_x(ink, (r0, r1), (c0 - 15, c1 + 15), side=side, min_len=min_len, max_len=max_len)
    if major and t:
        t = [x for x in t if x[1] >= major * max(n for _, n in t)]
    cols = sorted(p for p, _ in t)
    return Axis(cols, values, log=log, what=f"x ticks {[round(c) for c in cols]}")


def classify(img, palette, paper=225.0):
    f = img.astype(float)
    keys = list(palette)
    d = np.stack([((f - np.array(palette[k], float)) ** 2).sum(axis=2) for k in keys])
    cls = d.argmin(axis=0)
    dmin = np.sqrt(d.min(axis=0))
    cls[(f.mean(axis=2) > paper)] = -1
    return cls, keys, dmin


def trace(mask, c_start, c_end, seed_row=None, max_jump=25, min_run=3, occ=None):
    H, W = mask.shape
    centres = np.full(W, np.nan)
    halfw = np.full(W, np.nan)
    prev, thick, last_c = seed_row, None, c_start
    step = 1 if c_end >= c_start else -1
    for c in range(c_start, c_end + step, step):
        col = np.nonzero(mask[:, c])[0]
        rr = [(a, b) for a, b in runs(col) if b - a + 1 >= min_run]
        if not rr:
            continue
        if prev is None:
            a, b = max(rr, key=lambda r: r[1] - r[0])
        else:
            a, b = min(rr, key=lambda r: abs((r[0] + r[1]) / 2 - prev))
            if abs((a + b) / 2 - prev) > max_jump + 1.0 * abs(c - last_c - step):
                continue
        last_c = c
        if thick is not None and b - a + 1 > 1.8 * thick:
            a = max(a, int(round(prev - thick / 2)))
            b = min(b, int(round(prev + thick / 2)))
            if b < a:
                continue
        own = b - a + 1
        if occ is not None:
            # a line drawn on top (occ) may hide part of this one: the hidden part is anywhere under
            # the covering run, so the value is the middle of visible + covering ink, with all of it
            # in the interval
            # (up to 4 px of blended edge pixels may lie between the two inks)
            for k in range(1, 6):
                if a - k >= 0 and occ[a - k, c]:
                    a -= k
                    while a > 0 and occ[a - 1, c]:
                        a -= 1
                    break
            for k in range(1, 6):
                if b + k < H and occ[b + k, c]:
                    b += k
                    while b < H - 1 and occ[b + 1, c]:
                        b += 1
                    break
        centres[c] = (a + b + 1) / 2.0
        halfw[c] = (b - a + 1) / 2.0
        if b - a + 1 == own:
            thick = own if thick is None else 0.9 * thick + 0.1 * min(own, 1.5 * thick)
        prev = centres[c]
    return centres, halfw


def read_traced(centres, halfw, xax, yax, at, extra_px=0.0, interp_max=80, note=""):
    out = []
    W = len(centres)
    for x in at:
        c = float(xax.to_px(x))
        ci = int(round(c))
        if ci < 0 or ci >= W:
            out.append({"x": x, "y": None, "note": "outside the crop"})
            continue
        lo_c, hi_c = max(ci - 2, 0), min(ci + 3, W)
        win = centres[lo_c:hi_c]
        how = ""
        if np.isfinite(win).any():
            row = float(np.nanmedian(win))
            hw = float(np.nanmax(halfw[lo_c:hi_c]))
        else:
            left = [k for k in range(ci - 1, max(ci - interp_max, -1), -1) if np.isfinite(centres[k])]
            right = [k for k in range(ci + 1, min(ci + interp_max, W)) if np.isfinite(centres[k])]
            if left and right:
                kl, kr = left[0], right[0]
                row = float(centres[kl] + (centres[kr] - centres[kl]) * (c - kl) / (kr - kl))
                hw = float(max(halfw[kl], halfw[kr])) + abs(centres[kr] - centres[kl]) / 2
                how = f"interpolated between columns {kl} and {kr} (gap in the line); "
            elif left and ci - left[0] <= 20:
                row, hw = float(centres[left[0]]), float(halfw[left[0]]) + 2
                how = f"end of the line, {ci - left[0]} px before this column; "
            else:
                out.append({"x": x, "y": None, "note": "line not found near this column (hidden or ended)"})
                continue
        nb = centres[max(ci - 12, 0):ci + 13]
        ok = np.isfinite(nb)
        slope = abs(np.polyfit(np.nonzero(ok)[0], nb[ok], 1)[0]) if ok.sum() > 5 else 0.0
        dpx = hw + yax.misfit + slope * (xax.misfit + 2.0) + extra_px + 1.0
        y = float(yax.to_val(row))
        ya, yb = float(yax.to_val(row + dpx)), float(yax.to_val(row - dpx))
        out.append({"x": x, "y": y, "lo": min(ya, yb), "hi": max(ya, yb), "px": [c, row],
                    "px_lo": row + dpx, "px_hi": row - dpx,
                    "note": how + f"line half-width {hw:.1f} px, y misfit {yax.misfit:.1f} px, "
                            f"x misfit {xax.misfit:.1f} px" + (f", {note}" if note else "")})
    return out


def curve_panel(img, palette, name, xvals, yvals, at, seed, tol=60.0, max_jump=25, ink_thr=120.0,
                paper=225.0, min_run=3, extra_px=0.0, note="", xlog=False, ylog=False, occluders=()):
    """Read the curve of colour `name` (a key of palette) at x positions `at`.
    seed: (column, row) of a point on the curve, from which it is traced both ways."""
    ink = dark(img, ink_thr)
    yl, xl = frame(ink)
    xax = x_axis(ink, xl, xvals, log=xlog)
    yax = y_axis(ink, yl, yvals, log=ylog)
    cls, keys, dmin = classify(img, palette, paper=paper)
    mask = (cls == keys.index(name)) & (dmin < tol)
    mask[:, : yl[1] + 2] = False                         # the y-axis line (and a line drawn on it)
    mask[xl[0] - 1: xl[1] + 2, :] = False                # the x-axis line
    occ = None
    if occluders:
        occ = np.isin(cls, [keys.index(k) for k in occluders]) & (dmin < tol)
        note = (note + ", " if note else "") + f"drawn under the {'/'.join(occluders)} line where they overlap"
    c0, r0 = seed
    left_c, right_c = yl[1] + 3, img.shape[1] - 1
    cr, hr = trace(mask, int(c0), right_c, seed_row=r0, max_jump=max_jump, min_run=min_run, occ=occ)
    cl, hl = trace(mask, int(c0), left_c, seed_row=r0, max_jump=max_jump, min_run=min_run, occ=occ)
    cent = np.where(np.isfinite(cr), cr, cl)
    half = np.where(np.isfinite(hr), hr, hl)
    return read_traced(cent, half, xax, yax, at, extra_px=extra_px, note=note)


def markers(mask, open_px=15, min_area=200):
    """Blobs of a marker mask after hole filling and opening. Returns [(col, row, h, w)]."""
    m = ndi.binary_fill_holes(mask)
    m = ndi.binary_opening(m, structure=np.ones((open_px, open_px), bool))
    lab, n = ndi.label(m)
    out = []
    for i, sl in enumerate(ndi.find_objects(lab), start=1):
        blob = lab[sl] == i
        if int(blob.sum()) < min_area:
            continue
        rr = np.nonzero(blob.any(axis=1))[0]
        cc = np.nonzero(blob.any(axis=0))[0]
        out.append((sl[1].start + (cc.min() + cc.max()) / 2.0, sl[0].start + (rr.min() + rr.max()) / 2.0,
                    float(rr.max() - rr.min() + 1), float(cc.max() - cc.min() + 1)))
    out.sort(key=lambda t: t[0])
    return out


def marker_reading(xax, yax, col, row, h, cal_px=0.0, note=""):
    """A marker centred at (col, row): its value with an interval from the centre's precision."""
    prec = 2.0 + yax.misfit + cal_px
    y = float(yax.to_val(row))
    lo, hi = sorted([float(yax.to_val(row + prec)), float(yax.to_val(row - prec))])
    return {"x": float(xax.to_val(col)), "y": y, "lo": lo, "hi": hi, "px": [col, row],
            "px_lo": row + prec, "px_hi": row - prec,
            "note": f"marker centre (marker {h:.0f} px tall), y misfit {yax.misfit:.1f} px, "
                    f"x misfit {xax.misfit:.1f} px" + (f"; {note}" if note else "")}


def frame_lines(ink, min_frac=0.3):
    """Axes of a panel whose y-axis line is not covered: the leftmost long vertical black line and
    the lowest long horizontal one."""
    H, W = ink.shape
    vs = vlines(ink, int(min_frac * H))
    hs = hlines(ink, int(min_frac * W))
    if not vs or not hs:
        raise ValueError("axis lines not found")
    xl = max(hs, key=lambda h: h[1])
    c0, c1, r0, r1 = min(vs, key=lambda v: v[0])
    return (c0, c1, r0, max(r1, xl[1])), xl   # markers drawn on the axis may break the line: run it to the x axis


def marker_series(img, rgb, tol, xvals, yvals, at=(), xlog=False, ymax=None, open_px=21, min_area=400,
                  snap=None, interp=False, ink_thr=120.0, xmajor=0.0, others=()):
    """Markers of one colour in the plot box. With `at` empty, every marker is read at its own x.
    With `at` and snap (in x units, or a factor for a log axis), the marker nearest each x is read.
    With `at` and interp, the series is read at each x on the straight segment the figure draws
    between the markers on either side (linear in log10 x for a log axis).
    ymax: markers above this y value are legend entries, not data.
    others: colours of markers drawn over this series; their pixels count as this colour's for the
    hole filling, so a marker partly covered is still found (its centre is then less certain)."""
    ink = dark(img, ink_thr)
    yl, xl = frame_lines(ink)
    xax = x_axis(ink, xl, xvals, log=xlog, major=xmajor)
    # the ticks are ~60 px; a marker drawn on the axis may hide the root of a tick (up to 30 px),
    # and a marker touching the axis from the right leaves shorter runs
    yax = y_axis(ink, yl, yvals, min_len=25, gap0=30)
    m = near(img, rgb, tol)
    m[:, : yl[1] + 1] = False
    m[xl[0]:, :] = False
    if ymax is not None:
        m[: int(yax.to_px(ymax)), :] = False
    found = markers(m, open_px=open_px, min_area=min_area)
    if others and found:
        # a marker whose top or bottom edge is covered by another series' ink comes out short: its
        # centre is put half a full marker height from the edge that is seen
        cover = np.zeros(m.shape, bool)
        for o in others:
            cover |= near(img, o, tol)
        hm = float(np.median([h for _, _, h, _ in found]))
        fixed = []
        for c, r, h, w in found:
            if h < 0.8 * hm:
                top, bot = int(r - h / 2), int(r + h / 2)
                cc = slice(int(c - w / 2), int(c + w / 2) + 1)
                if cover[max(top - 30, 0):top, cc].any():
                    r, h = bot - hm / 2, hm
                elif cover[bot + 1:bot + 31, cc].any():
                    r, h = top + hm / 2, hm
            fixed.append((c, r, h, w))
        found = fixed
    if not found:
        return [{"x": float(x), "y": None, "note": "no marker of this colour found"} for x in at]
    if not at:
        return [marker_reading(xax, yax, c, r, h) for c, r, h, w in found]
    out = []
    xs = np.array([float(xax.to_val(c)) for c, r, h, w in found])
    for x in at:
        x = float(x)
        if interp:
            u = np.log10(xs) if xlog else xs
            ux = np.log10(x) if xlog else x
            k = int(np.searchsorted(u, ux))
            if k == 0 or k == len(u):
                out.append({"x": x, "y": None, "note": "outside the markers of this series"})
                continue
            (c0, r0, h0, _), (c1, r1, h1, _) = found[k - 1], found[k]
            f = (ux - u[k - 1]) / (u[k] - u[k - 1])
            col, row = c0 + f * (c1 - c0), r0 + f * (r1 - r0)
            rd = marker_reading(xax, yax, col, row, max(h0, h1),
                                note=f"on the line drawn between the markers at x = {xs[k - 1]:.4g} and {xs[k]:.4g}")
        else:
            d = np.abs(np.log10(xs / x)) if xlog else np.abs(xs - x)
            k = int(np.argmin(d))
            lim = np.log10(snap) if xlog else snap
            if d[k] > lim:
                out.append({"x": x, "y": None, "note": f"no marker within {snap} of this x (nearest at {xs[k]:.4g})"})
                continue
            c, r, h, w = found[k]
            rd = marker_reading(xax, yax, c, r, h, note=f"marker found at x = {xs[k]:.4g}")
        rd["x"] = x
        out.append(rd)
    return out
