"""Shared reading code for the figures of zagotta1994 (scanned 1994 journal figures, black ink).

Everything is found in the rendered crop itself:

Axes. Ink is a pixel darker than 128. The y axis is the leftmost group of columns whose longest
ink run is over 40% of the crop height; the x axis the lowest group of rows whose longest run is
over 40% of the width (a `box` restricts the search where a neighbouring panel or text could
interfere).

Ticks. y ticks point left: in every row, the ink running left from the axis without a break; a
group of rows where it runs 6 to 150 px is a tick, its length the longest run. x ticks point
down from the x axis, found the same way. Ticks at least `major` (0.7) times the longest are the
labelled ticks; they are matched in order to the printed labels the caller gives (lowest value
first), and a straight line is fitted (to log10 of the labels on a log axis). The largest misfit
in px is reported and widens every interval. A label count that does not match the tick count
raises: the calibration is then refused, not guessed.

Filled markers. Ink farther than `core` px from paper (the distance transform) is only found
inside filled markers when `core` is above the half-width of every line; each group of it is
one marker, its centre the group's centroid. Where a marker sits on a curve the group is pulled
a little toward the curve: the interval allows `marker_err` px for that.

Error bars. From a marker's centre the stem is followed up and down in a band of +/- `band` px
around the centre column while ink continues (gaps of 2 px allowed). The cap is the outermost
group of rows near the stem's end whose ink segment through the stem is 0.4 to 2 cap widths
wide and centred on the stem; the bar end is the middle of the cap. If no cap is found the end of
the run is taken and the outer bound widened by a line width. An end that stays inside the marker
(within R + 3 px of its centre) is reported as at most the marker's edge.

Curves. In a column the ink runs inside the plot (away from the axes) are listed from the top;
the caller chooses which. A run's centre is the value and its half-length (at least half the line
width) plus the misfit is the interval.
"""

import numpy as np
from scipy import ndimage as ndi

INK = 128


def ink_of(image, thr=INK):
    a = np.asarray(image)
    if a.ndim == 3:
        a = a[..., :3].astype(float).mean(axis=2)
    return a < thr


def runs(v):
    d = np.diff(np.concatenate([[0], np.asarray(v, int), [0]]))
    return list(zip(np.flatnonzero(d == 1).tolist(), np.flatnonzero(d == -1).tolist()))


def longest(v):
    return max([e - s for s, e in runs(v)] or [0])


def _group(idx):
    """Contiguous groups of sorted indices, as (first, last + 1)."""
    out = []
    for i in idx:
        if out and i <= out[-1][1] + 1:
            out[-1][1] = i
        else:
            out.append([i, i])
    return [(a, b + 1) for a, b in out]


def _ticks(length, min_tick, lw):
    """ticks from the ink length beyond an axis at each position: each group of positions where
    it is 6 to 150 px; within a group, its core (length at least 0.8 of the group's longest) must
    be at most 3 line widths wide (a marker or glyph touching the axis around a tick is left
    aside this way). Returns (centre, length)."""
    out = []
    for s, e in runs((length >= min_tick) & (length < 150)):
        mx = int(length[s:e].max())
        core = [(a + s, b + s) for a, b in runs(length[s:e] >= 0.8 * mx)]
        a, b = max(core, key=lambda ab: ab[1] - ab[0])
        if b - a <= 3 * lw:
            out.append(((a + b - 1) / 2.0, mx))
    return out


def _fit(pos, labels, log, name):
    v = np.log10(labels) if log else np.asarray(labels, float)
    if len(pos) != len(labels):
        raise RuntimeError(f"{name}: {len(pos)} long ticks at {[round(p) for p in pos]} for {len(labels)} labels")
    b, a = np.polyfit(pos, v, 1)
    mis = float(np.max(np.abs((v - (a + b * np.asarray(pos))) / b)))
    return a, b, mis


class Cal:
    def __init__(self, image, y_labels, x_labels, ylog=False, xlog=False, box=None, major=0.7,
                 y_tick_side="left", min_tick=6):
        ink = ink_of(image)
        self.ink = ink
        H, W = ink.shape
        r0, c0, r1, c1 = box if box else (0, 0, H, W)
        sub = ink[r0:r1, c0:c1]
        h, w = sub.shape
        colrun = np.array([longest(sub[:, c]) for c in range(w)])
        cols = np.flatnonzero(colrun > 0.4 * h)
        g = _group(cols)[0]
        self.ya0, self.ya1 = g[0] + c0, g[1] + c0
        rowrun = np.array([longest(sub[r]) for r in range(h)])
        rows = np.flatnonzero(rowrun > 0.4 * w)
        g = _group(rows)[-1]
        self.xa0, self.xa1 = g[0] + r0, g[1] + r0
        self.lw = max(self.ya1 - self.ya0, self.xa1 - self.xa0)
        # y ticks: ink running left of the y axis
        left = np.zeros(H, int)
        for r in range(r0, min(r1, self.xa1 + 2)):
            n = 0
            while self.ya0 - 1 - n >= c0 and ink[r, self.ya0 - 1 - n]:
                n += 1
            left[r] = n
        yt = _ticks(left, min_tick, self.lw)
        mx = max(n for _, n in yt)
        ypos = sorted([p for p, n in yt if n >= major * mx], reverse=True)  # lowest value first
        self.ya, self.yb, mis_y = _fit(ypos, y_labels, ylog, "y")
        self.ylog = ylog
        # x ticks: ink running down from the x axis
        down = np.zeros(W, int)
        for c in range(max(c0, self.ya0 - 2), c1):
            n = 0
            while self.xa1 + n < r1 and ink[self.xa1 + n, c]:
                n += 1
            down[c] = n
        xt = _ticks(down, min_tick, self.lw)
        mx = max(n for _, n in xt)
        xpos = sorted([p for p, n in xt if n >= major * mx])
        self.xa, self.xb, mis_x = _fit(xpos, x_labels, xlog, "x")
        self.xlog = xlog
        self.mis = max(mis_x, mis_y, 0.5)
        self.yticks, self.xticks = ypos, xpos

    # pixel <-> value
    def y(self, row):
        v = self.ya + self.yb * row
        return float(10 ** v) if self.ylog else float(v)

    def x(self, col):
        v = self.xa + self.xb * col
        return float(10 ** v) if self.xlog else float(v)

    def col(self, x):
        v = np.log10(x) if self.xlog else x
        return float((v - self.xa) / self.xb)

    def row(self, y):
        v = np.log10(y) if self.ylog else y
        return float((v - self.ya) / self.yb)

    def interior(self, pad=None):
        """mask of the plot interior, away from the axes by `pad` px"""
        pad = self.lw + 2 if pad is None else pad
        m = np.zeros_like(self.ink)
        m[:self.xa0 - pad, self.ya1 + pad:] = True
        return m


def disks(cal, core, min_area=20, region=None, min_R=0.0):
    """filled markers: groups of ink farther than `core` px from paper, inside the plot, whose
    deepest pixel is at least `min_R` px from paper (a marker's radius; thick lines are shallower)"""
    edt = ndi.distance_transform_edt(cal.ink)
    inside = np.zeros_like(cal.ink)
    inside[:cal.xa1, cal.ya0:] = True  # a marker may sit on an axis
    m = (edt > core) & inside
    if region is not None:
        m &= region
    lab, n = ndi.label(m)
    out = []
    for i, sl in enumerate(ndi.find_objects(lab), start=1):
        rr, cc = np.nonzero(lab[sl] == i)
        if len(rr) < min_area:
            continue
        d = edt[sl] * (lab[sl] == i)
        R = float(d.max())
        if R < min_R:
            continue
        # the centre: the deepest pixels (within 1.5 px of the deepest); a curve through the
        # marker adds shallower ink on one side, which moves the deepest point less than the
        # centroid of the whole group
        rr, cc = np.nonzero(d >= R - 1.5)
        out.append(dict(row=float(rr.mean() + sl[0].start), col=float(cc.mean() + sl[1].start), R=R,
                        h=int(rr.max() - rr.min() + 1), w=int(cc.max() - cc.min() + 1)))
    # a marker on a curve can leave a second, shallower lobe of deep ink beside it: of two
    # groups closer than two marker radii, only the deeper is a marker
    keep = []
    for m in sorted(out, key=lambda m: -m["R"]):
        if all((m["row"] - k["row"]) ** 2 + (m["col"] - k["col"]) ** 2 > (2 * k["R"]) ** 2 for k in keep):
            keep.append(m)
    return sorted(keep, key=lambda m: m["col"])


def _segment(ink, r, c):
    """ink segment of row r containing column c, as (left, right) or None"""
    if not ink[r, c]:
        return None
    a = c
    while a - 1 >= 0 and ink[r, a - 1]:
        a -= 1
    b = c
    while b + 1 < ink.shape[1] and ink[r, b + 1]:
        b += 1
    return a, b


def bar_end(cal, row, col, R, step, band=3, cap_w=(14, 90), stop=None):
    """follow the stem from a marker centre; step -1 up, +1 down. Returns (end_row, how)"""
    ink = cal.ink
    H = ink.shape[0]
    c = int(round(col))
    r = int(round(row))
    last = r
    gap = 0
    lim_lo = 0 if stop is None else stop[0]
    lim_hi = H - 1 if stop is None else stop[1]
    # the stem's column: just outside the marker, the middle of the ink segment nearest the
    # centre column, if that segment is thin (a stem, not a curve)
    cands = {c - 6, c - 3, c, c + 3, c + 6}
    for k in range(int(R) + 4, int(R) + 200):
        rr = int(round(row)) + step * k
        if not (lim_lo <= rr <= lim_hi):
            break
        segs = [(a, b) for a, b in runs(ink[rr, c - 30:c + 31]) if b - a <= 2 * cal.lw and a > 0 and b < 61
                and abs((a + b - 1) / 2.0 - 30) <= 22]
        if segs:
            a, b = min(segs, key=lambda ab: abs((ab[0] + ab[1]) / 2.0 - 30))
            cands.add(c - 30 + int(round((a + b - 1) / 2.0)))
            break

    def follow(cc):
        r, last, gap = int(round(row)), int(round(row)), 0
        while lim_lo <= r + step <= lim_hi:
            r += step
            if ink[r, cc - band:cc + band + 1].any():
                last, gap = r, 0
            else:
                gap += 1
                if gap > 2:
                    break
        return last

    # the stem may be hidden under a curve for a stretch: the candidate column whose ink goes
    # farthest is the stem
    ends = sorted(((abs(follow(cc) - row), cc) for cc in cands), reverse=True)
    c = ends[0][1]
    last = follow(c)
    r = last
    reached_stop = not (lim_lo <= last + step <= lim_hi) or (stop is not None and last in stop)
    if abs(last - row) <= R + 3:
        return None, "hidden"
    # the stem's own width (the lower quartile of the ink segments through it: rows where a
    # curve or the cap crosses are wider); a cap is at least 1.8 times as wide
    ws = []
    for rr in range(int(round(row)) + step * (int(R) + 2), last, step):
        seg = _segment(ink, rr, c) if ink[rr, c] else None
        if seg:
            ws.append(seg[1] - seg[0] + 1)
    if ws:
        cap_w = (max(cap_w[0], 1.8 * float(np.percentile(ws, 25))), cap_w[1])
    # the cap: the outermost rows near the end whose segment through the stem is cap-like
    capr = []
    rr = last
    while abs(rr - row) > R and abs(rr - last) < 60:
        cc = None
        for dc in range(-band, band + 1):
            if ink[rr, c + dc]:
                cc = c + dc
                break
        seg = _segment(ink, rr, cc) if cc is not None else None
        if seg:
            w = seg[1] - seg[0] + 1
            mid = (seg[0] + seg[1]) / 2.0
            if cap_w[0] <= w <= cap_w[1] and abs(mid - col) <= 6:
                capr.append(rr)
            elif capr:
                break
        rr -= step
    if capr:
        return (min(capr) + max(capr)) / 2.0, "cap"
    return float(last) - step * cal.lw / 2.0, "stop" if reached_stop else "run"


def marker_reading(cal, m, x_err_px, marker_err=4.0, bars=True, stop=None, note="", only=None):
    """only = "bottom": read the lower bar end alone and mirror it (the upper stem is shared
    with another marker's bar in the same column)"""
    err = marker_err + cal.mis
    x = cal.x(m["col"])
    y = cal.y(m["row"])
    lo, hi = sorted([cal.y(m["row"] + err), cal.y(m["row"] - err)])
    res = {"x": x, "y": y, "lo": min(lo, y), "hi": max(hi, y), "px": [m["col"], m["row"]],
           "px_lo": m["row"] - err, "px_hi": m["row"] + err}
    notes = [note] if note else []
    if bars:
        R = m["R"]
        top, how_t = bar_end(cal, m["row"], m["col"], R, -1, stop=stop) if only != "bottom" else (None, "hidden")
        bot, how_b = bar_end(cal, m["row"], m["col"], R, +1, stop=stop)
        if only == "bottom":
            notes.append("upper bar end not read (its stem runs into another marker's bar): mirrored")
        if top is None and bot is None:
            top, bot = m["row"] - R, m["row"] + R
            notes.append("error bar hidden inside the marker: at most the marker")
        elif top is None:
            top = m["row"] - (bot - m["row"])
            if only != "bottom":
                notes.append("upper bar end hidden in the marker: mirrored from the lower")
        elif bot is None:
            bot = m["row"] + (m["row"] - top)
            notes.append("lower bar end hidden: mirrored from the upper")
        e = cal.mis + 2.0
        wt = e + (0 if how_t == "cap" else cal.lw)
        wb = e + (0 if how_b == "cap" else cal.lw)
        if how_t != "cap" or how_b != "cap":
            notes.append(f"bar ends found by {how_t} (top) and {how_b} (bottom)")
        res.update(bar_hi=cal.y(top), bar_lo=cal.y(bot), bar_hi_outer=cal.y(top - wt), bar_lo_outer=cal.y(bot + wb))
        if cal.yb > 0:  # rows increase upward (never here, but keep it consistent)
            res["bar_hi"], res["bar_lo"] = res["bar_lo"], res["bar_hi"]
    res["note"] = f"marker at column {m['col']:.1f}, row {m['row']:.1f}, depth {m['R']:.0f} px; x to +/- {abs(cal.xb) * x_err_px:.2g}" + (
        "; " + "; ".join(notes) if notes else "")
    return res


def column_runs(cal, col, region=None, min_len=1):
    """ink runs in column `col` inside the plot interior, top first: (start, end)"""
    m = cal.interior()
    if region is not None:
        m = m & region
    v = cal.ink[:, int(round(col))] & m[:, int(round(col))]
    return [(s, e) for s, e in runs(v) if e - s >= min_len]


def curve_value(cal, x, s, e, lw_curve, note=""):
    mid = (s + e - 1) / 2.0
    half = max((e - s) / 2.0, lw_curve / 2.0) + cal.mis
    y = cal.y(mid)
    lo, hi = sorted([cal.y(mid + half), cal.y(mid - half)])
    return {"x": float(x), "y": y, "lo": min(lo, y), "hi": max(hi, y), "px": [cal.col(x), mid],
            "px_lo": mid - half, "px_hi": mid + half, "note": note or f"run rows {s}-{e - 1}"}
