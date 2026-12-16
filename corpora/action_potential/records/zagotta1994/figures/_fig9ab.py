"""Shared reading code for Fig. 9 A and B (PDF p. 21): open- and closed-duration histograms, drawn as
an outline of bars (counts per bin, bins of equal width in log duration) with the Fig. 7 model's
smooth prediction drawn over them. The duration axis is logarithmic (labels 0.1, 1, 10, 100 ms) and
the frequency axis a square-root scale (ticks at rows whose distances from 0 go as the square roots
of their labels).

The scan is coarse: one scan pixel is about 13 px of the 2000 dpi render, so strokes step by that
much and a stroke's centre wanders by up to half a line width.

Calibration: _common.py, with the y labels given as their square roots (a straight line in
sqrt(count)) and the value squared back; x on log10 of the labels. Each panel's file says which
ticks it matches.

Bar tops (flat_segments). In every column the ink runs inside the plot are listed; thin runs (at
most 1.5 line widths) are chained across neighbouring columns while their centres stay within half
a line width of the chain's mean row (a thicker run through that row, up to 4 line widths, where
the smooth curve crosses, continues the chain for at most 40 columns). Chains are split into
stretches whose points all lie within half a line width of the stretch's median, and a stretch is
a bar top when it is at least 24 columns long, slopes by at most 0.3 px/px, and has a bar side at
one of its ends: within a line width of the end, a vertical run of at least two line widths that
starts or ends at the top's row (a corner). The smooth curve has no corners (where it passes a bar
side the side runs on through it), so its own flat stretches near its peak are left aside unless
they end on a side. A top runs from side to side where its sides were found.

Bins (histogram_flat). The bin grid is a whole number of bins per decade (4 to 16; the decade's
length comes from the calibration) and a phase, chosen to put the most found bar sides on grid
lines (within 4 px) above what a random set of sides would hit, its period then refined by least
squares on those sides; the reading reports the grid, the number of sides on it and their largest
misfit. From the first top to the last, each bin takes the top that spans at least 60% of it. Two
such tops (bar and curve) leave it unread; none, with ink in its middle column (the curve crossing
the bar top), leaves it unread; none and no ink above the axis is a bin with no events (0).

A count's interval is the stroke's half-thickness (at least half a line width) plus the
calibration misfit, in rows, carried through the square. The x of a bin is its geometric middle."""
import importlib.util
import math
from pathlib import Path

import numpy as np

_spec = importlib.util.spec_from_file_location("zag_common", Path(__file__).with_name("_common.py"))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)


def calibrate(image, y_labels, x_labels, min_tick=6, major=0.7):
    return F.Cal(image, [math.sqrt(v) for v in y_labels], x_labels, xlog=True,
                 min_tick=min_tick, major=major)


def grid(cal, cols, n_range=(4, 16)):
    cols = np.array(cols, float)
    decade = abs(1.0 / cal.xb)
    best = None
    for nb in range(n_range[0], n_range[1] + 1):
        p = decade / nb
        for ph in np.arange(0, p, 1.0):
            d = (cols - ph) / p
            n = int(np.sum(np.abs(d - np.round(d)) * p <= 4))
            score = n - len(cols) * 9.0 / p
            if best is None or score > best[0]:
                best = (score, p, ph)
    _, p, ph = best
    d = (cols - ph) / p
    on = np.abs(d - np.round(d)) * p <= 4
    k = np.round(d[on])
    if on.sum() >= 3:
        p, ph = np.polyfit(k, cols[on], 1)
        ph = float(ph)
    res = float(np.max(np.abs(cols[on] - (ph + p * k)))) if on.sum() else 0.0
    return float(p), ph, int(on.sum()), res


def _side(cal, c, row, interior):
    lw = cal.lw
    r = int(round(row))
    hits = []
    for cc in range(max(c - lw, 0), min(c + lw + 1, cal.ink.shape[1])):
        for s, e in F.runs(cal.ink[:, cc] & interior[:, cc]):
            if e - s >= 2 * lw and (abs(s - r) <= lw or abs(e - r) <= lw):
                hits.append(cc)
                break
    return float(np.mean(hits)) if hits else None


def flat_segments(cal, min_len=24, max_gap=40, max_slope=0.3):
    """bar tops: (col0, col1, row, thickness, left side or None, right side or None)"""
    lw = cal.lw
    drift = lw / 2.0
    interior = cal.interior()
    W = cal.ink.shape[1]
    open_, done = [], []
    for c in range(cal.ya1 + lw + 2, W):
        rr = F.runs(cal.ink[:, c] & interior[:, c])
        thin = [((s + e - 1) / 2.0, e - s) for s, e in rr if e - s <= 1.5 * lw]
        thick = [(s, e) for s, e in rr if 1.5 * lw < e - s <= 4 * lw]
        used = set()
        nxt = []
        for sg in open_:
            m = sg["sum"] / sg["n"]
            hit = [i for i, (mc, _) in enumerate(thin) if abs(mc - m) <= drift and i not in used]
            if hit:
                i = min(hit, key=lambda i: abs(thin[i][0] - m))
                used.add(i)
                sg["sum"] += thin[i][0]
                sg["n"] += 1
                sg["th"].append(thin[i][1])
                sg["pts"].append((c, thin[i][0]))
                sg["gap"] = 0
                nxt.append(sg)
            elif any(s <= m < e for s, e in thick) and sg["gap"] < max_gap:
                sg["gap"] += 1
                nxt.append(sg)
            else:
                done.append(sg)
        for i, (mc, t) in enumerate(thin):
            if i not in used:
                nxt.append(dict(sum=mc, n=1, th=[t], gap=0, pts=[(c, mc)]))
        open_ = nxt
    done.extend(open_)
    out = []
    for sg in done:
        pts, ths = sg["pts"], sg["th"]
        i = 0
        while i < len(pts):
            j = i + 1
            while j < len(pts) and pts[j][0] - pts[j - 1][0] <= max_gap + 1:
                med = float(np.median([m for _, m in pts[i:j + 1]]))
                if max(abs(m - med) for _, m in pts[i:j + 1]) > drift:
                    break
                j += 1
            seg = pts[i:j]
            c0, c1 = seg[0][0], seg[-1][0] + 1
            if c1 - c0 >= min_len and len(seg) >= 0.6 * min_len:
                cc, mm = np.array(seg).T
                row = float(np.mean(mm))
                if abs(np.polyfit(cc, mm, 1)[0]) <= max_slope:
                    sl = _side(cal, c0, row, interior)
                    sr = _side(cal, c1 - 1, row, interior)
                    if sl is not None or sr is not None:
                        out.append((int(c0), int(c1), row, float(np.median(ths[i:j])), sl, sr))
            i = j
    return sorted(out, key=lambda t: (t[0], t[1], t[2]))


def histogram_flat(image, y_labels, x_labels, label=None, min_tick=6, major=0.7, min_len=24,
                   bins_per_decade=(4, 16)):
    """label: (row0, col0, row1, col1) of the panel's voltage label inside the plot, blanked
    before the bars are looked for"""
    cal = calibrate(image, y_labels, x_labels, min_tick=min_tick, major=major)
    if label is not None:
        r0, c0, r1, c1 = label
        cal.ink = cal.ink.copy()
        cal.ink[r0:r1, c0:c1] = False
    raw = flat_segments(cal, min_len=min_len)
    segs = [(sl if sl is not None else a, sr if sr is not None else b, row, th) for a, b, row, th, sl, sr in raw]
    sides = [t[4] for t in raw if t[4] is not None] + [t[5] for t in raw if t[5] is not None]
    p, ph, n_on, res = grid(cal, sides, n_range=bins_per_decade)
    lw = cal.lw
    k0 = int(math.floor((min(s[0] for s in segs) - ph) / p + 0.3))
    k1 = int(math.ceil((max(s[1] for s in segs) - ph) / p - 0.3))
    axis = (cal.xa0 + cal.xa1 - 1) / 2.0
    interior = cal.interior()
    out = []
    for k in range(k0, k1):
        cl, cr = ph + p * k, ph + p * (k + 1)
        x = math.sqrt(cal.x(cl) * cal.x(cr))
        cover = [sg for sg in segs if min(sg[1], cr) - max(sg[0], cl) >= 0.6 * (cr - cl)]
        base = (f"bin between columns {cl:.0f} and {cr:.0f} (grid of {p:.1f} px = 1/{round(abs(1 / cal.xb) / p)} decade "
                f"from {n_on} bar sides, largest misfit {res:.1f} px)")
        if len(cover) > 1:
            out.append({"x": x, "y": None, "note": base + f": {len(cover)} flat strokes across it (bar top and curve), not told apart"})
            continue
        if not cover:
            mid = int(round((cl + cr) / 2.0))
            if (cal.ink[:, mid] & interior[:, mid]).any():
                out.append({"x": x, "y": None, "note": base + ": no flat top across it (the curve crosses it), not read"})
            else:
                out.append({"x": x, "y": 0.0, "lo": 0.0,
                            "hi": float(max(cal.ya + cal.yb * (axis - lw - cal.mis), 0) ** 2),
                            "px": [mid, axis], "px_lo": axis - lw - cal.mis, "px_hi": axis,
                            "note": base + ": no ink above the axis, no events"})
            continue
        a, b, row, th = cover[0]
        half = max(th, lw) / 2.0 + cal.mis
        y = max(cal.ya + cal.yb * row, 0.0) ** 2
        lo = max(cal.ya + cal.yb * (row + half), 0.0) ** 2
        hi = max(cal.ya + cal.yb * (row - half), 0.0) ** 2
        out.append({"x": x, "y": y, "lo": min(lo, y), "hi": max(hi, y), "px": [(cl + cr) / 2.0, row],
                    "px_lo": row - half, "px_hi": row + half,
                    "note": base + f": flat top at row {row:.0f} over columns {a:.0f}-{b:.0f}"})
    # a histogram's bars are points, not positions asked for: the bins left unread are not
    # returned (figures.md says which and why)
    return [o for o in out if o["y"] is not None], cal, segs
