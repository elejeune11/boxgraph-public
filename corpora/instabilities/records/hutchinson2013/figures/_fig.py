"""Shared reading code for the plots of hutchinson2013 (pages rendered at the dpi in figures.yaml).

The plots are line art with blue axes (left and bottom only, no box) and black curves.

Calibration, all from the image:
  * the bottom axis is the row whose longest run of blue ink is longest (the lowest such row band),
    the left axis the column whose longest run of blue ink is longest; each axis's coordinate is the
    centre of its band;
  * tick marks are short runs of blue ink standing off an axis (above or below the bottom axis,
    right or left of the left axis), min_tick..max_tick px long; adjacent columns (rows) are grouped
    and each group's centre is a tick position;
  * the ticks are matched in order to the printed tick labels given in each reading's SPEC (labels at
    an axis end may be put at the other axis line itself, "lo"); a straight line (in log10 for a log
    axis) is fitted through the matched positions and the largest misfit, in px, is added to every
    interval.

Curves are traced column by column from a seed (the k-th run of black ink from the bottom in the
column at a given x, or the run nearest a given y there: a choice of curve, not a value). At each
column the run nearest a prediction (a quadratic fit to the last traced columns) is kept, so a trace
carries on through a crossing:
  * clean: a run no longer than the line's vertical thickness + q: its centre is the value;
  * fused: a longer run (another curve, a leader line, text): the value is the prediction clipped to
    the run, the interval the whole run less half a line width at each end;
  * ambiguous: two runs about equally near the prediction: the interval spans both;
  * gap: no run near the prediction: the prediction is carried for at most max_gap columns.
Intervals (95%): centre +- (q + misfit + 1 px), widened as above, plus |slope| (q + x misfit).
"""

import math

import numpy as np


def rgb(image):
    return np.asarray(image)[..., :3].astype(int)


def blue_mask(image):
    a = rgb(image)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    return (b - r > 50) & (b - g > 35)


def black_mask(image, level=330):
    a = rgb(image)
    chroma = np.max(a, axis=2) - np.min(a, axis=2)
    return (a.sum(axis=2) < level) & (chroma < 45)


def _runs(v):
    d = np.diff(np.concatenate([[0], np.asarray(v, int), [0]]))
    return list(zip(np.flatnonzero(d == 1).tolist(), np.flatnonzero(d == -1).tolist()))


def _longest(v):
    return max((b - a for a, b in _runs(v)), default=0)


def _band(profile, frac=0.8):
    """The band of consecutive indices around the maximum of profile above frac * max."""
    i = int(np.argmax(profile))
    lo = hi = i
    while lo - 1 >= 0 and profile[lo - 1] > frac * profile[i]:
        lo -= 1
    while hi + 1 < len(profile) and profile[hi + 1] > frac * profile[i]:
        hi += 1
    return lo, hi


def axes(fmask):
    H, W = fmask.shape
    rl = np.array([_longest(fmask[i]) for i in range(H)])
    cl = np.array([_longest(fmask[:, j]) for j in range(W)])
    # the bottom axis: the lowest band of rows with a run near the longest
    rows = np.flatnonzero(rl > 0.8 * rl.max())
    bot = rows.max()
    b_lo = bot
    while b_lo - 1 in set(rows.tolist()):
        b_lo -= 1
    l_lo, l_hi = _band(cl)
    return {"bottom": (int(b_lo), int(bot)), "left": (int(l_lo), int(l_hi)),
            "c_bottom": (b_lo + bot) / 2, "c_left": (l_lo + l_hi) / 2}


def _groups(lengths, lo, hi, off):
    out, cur = [], []
    for i, n in enumerate(list(lengths) + [0]):
        if lo <= n <= hi:
            cur.append(i)
        elif cur:
            if len(cur) <= 25:
                out.append(off + (cur[0] + cur[-1]) / 2.0)
            cur = []
    return out


def _count(seq):
    n = 0
    while n < len(seq) and seq[n]:
        n += 1
    return n


def ticks(fmask, ax, min_tick=15, max_tick=120):
    H, W = fmask.shape
    b0, b1 = ax["bottom"]
    l0, l1 = ax["left"]
    xs_len = []
    for c in range(W):
        up = _count(fmask[:b0, c][::-1])
        dn = _count(fmask[b1 + 1:, c])
        xs_len.append(max(up, dn) if c > l1 + 4 or c < l0 - 4 else 0)
    ys_len = []
    for r in range(H):
        rt = _count(fmask[r, l1 + 1:])
        lf = _count(fmask[r, :l0][::-1])
        ys_len.append(max(rt, lf) if r < b0 - 4 or r > b1 + 4 else 0)
    return _groups(xs_len, min_tick, max_tick, 0), _groups(ys_len, min_tick, max_tick, 0)


class Axis:
    def __init__(self, pix, vals, log):
        self.log = log
        p = np.array(pix, float)
        v = np.log10(vals) if log else np.array(vals, float)
        self.b, self.a = np.polyfit(p, v, 1)
        self.misfit = float(np.max(np.abs((v - self.a) / self.b - p))) if len(p) > 2 else 0.0

    def val(self, px):
        u = self.a + self.b * px
        return 10 ** u if self.log else u

    def px(self, val):
        u = math.log10(val) if self.log else val
        return (u - self.a) / self.b


def calibrate(image, spec):
    fmask = blue_mask(image)
    ax = axes(fmask)
    tx, ty = ticks(fmask, ax, spec.get("min_tick", 15), spec.get("max_tick", 120))
    out = {"axes": ax}
    for name, tk, origin in (("x", tx, ax["c_left"]), ("y", sorted(ty, reverse=True), ax["c_bottom"])):
        s = spec[name]
        found = [p for p in tk if s.get("min_px", -1e9) <= p <= s.get("max_px", 1e9)]
        labels = list(s["ticks"])
        if len(found) != len(labels):
            raise ValueError(f"{name}: found {len(found)} ticks at {[round(p) for p in found]}, "
                             f"expected {len(labels)} for {labels}; axes {ax}")
        pix, vals = list(found), labels
        if s.get("lo") is not None:
            pix = [origin] + pix
            vals = [s["lo"]] + vals
        out[name] = Axis(pix, vals, s.get("log", False))
    return out


def curve_mask(image, spec, ax):
    m = black_mask(image, spec.get("level", 330))
    out = np.zeros_like(m)
    pad = spec.get("pad", 10)
    out[:ax["bottom"][0] - pad, ax["left"][1] + pad:] = m[:ax["bottom"][0] - pad, ax["left"][1] + pad:]
    for x0, y0, x1, y1 in spec.get("blank", []):
        out[y0:y1, x0:x1] = False
    return out


def trace(mask, c0, r0, c_end, w, max_gap=40, q=6):
    step = 1 if c_end >= c0 else -1
    pts, hist, gap = {}, [], 0
    for c in range(c0, c_end + step, step):
        if len(hist) >= 40:
            hc = np.array([h[0] for h in hist[-200:]], float) - c
            hr = np.array([h[1] for h in hist[-200:]], float)
            _, p1, p0 = np.polyfit(hc, hr, 2)
            pred, slope = p0, p1
        elif len(hist) >= 3:
            k, k0 = np.polyfit([h[0] for h in hist], [h[1] for h in hist], 1)
            pred, slope = k * c + k0, k
        elif hist:
            pred, slope = hist[-1][1], 0.0
        else:
            pred, slope = r0, 0.0
        th = w * math.sqrt(1 + slope * slope)
        lim = max(2 * th, 40)
        cands = []
        for a, b in _runs(mask[:, c]):
            d = 0 if a <= pred <= b else min(abs(a - pred), abs(b - 1 - pred))
            if d <= lim:
                cands.append((d, a, b))
        cands.sort()
        if not cands:
            gap += 1
            if gap > max_gap:
                break
            pts[c] = (pred, pred, pred, "gap", slope)
            continue
        gap = 0
        _, a, b = cands[0]
        if len(cands) > 1 and cands[1][0] < cands[0][0] + th:
            lo = min(a, cands[1][1]) + th / 2
            hi = max(b, cands[1][2]) - 1 - th / 2
            pts[c] = (min(max(pred, lo), hi), lo, hi, "ambiguous", slope)
            continue
        if b - a <= th + q:
            ctr = (a + b - 1) / 2
            pts[c] = (ctr, ctr, ctr, "clean", slope)
        else:
            lo, hi = a + th / 2, b - 1 - th / 2
            ctr = min(max(pred, lo), hi)
            pts[c] = (ctr, lo, hi, "fused", slope)
        hist.append((c, ctr))
    return pts


def read_curve(image, at, spec):
    return _read_curve(image, at, spec)


def _read_curve(image, at, spec):
    cal = calibrate(image, spec)
    X, Y, ax = cal["x"], cal["y"], cal["axes"]
    mis = max(X.misfit, Y.misfit)
    mask = curve_mask(image, spec, ax)
    w = spec.get("w", 8.0)
    q = spec.get("q", 6)
    seeds = spec["seeds"] if "seeds" in spec else [spec["seed"]]
    W = mask.shape[1]
    traces = []
    for seed in seeds:
        # each seed: [x, k] (k-th run from the bottom at x) or [x, "near", y] (run nearest y at x)
        c0 = int(round(X.px(seed[0])))
        runs = _runs(mask[:, c0])
        if seed[1] == "near":
            ry = Y.px(seed[2])
            a, b = min(runs, key=lambda ab: abs((ab[0] + ab[1] - 1) / 2 - ry))
        else:
            a, b = sorted(runs, key=lambda ab: -ab[0])[seed[1]]
        r0 = (a + b - 1) / 2
        pts = trace(mask, c0, r0, W - 2, w, spec.get("max_gap", 40), q)
        pts.update(trace(mask, c0, r0, ax["left"][1] + spec.get("pad", 10) + 1, w, spec.get("max_gap", 40), q))
        traces.append((seed[0], pts))
    out = []
    for x in at:
        c = int(round(X.px(x)))
        # the trace from the seed nearest in x (so that no reading relies on a trace through a crossing
        # when a seed is given on each side of it)
        pts = min(traces, key=lambda t: abs(t[0] - x))[1]
        if c not in pts:
            out.append({"x": x, "y": None, "note": "outside the traced part of the curve"})
            continue
        ctr, lo, hi, kind, slope = pts[c]
        pad = q + Y.misfit + 1
        if kind == "gap":
            pad = spec.get("gap_px", 10) + Y.misfit
        pad += abs(slope) * (X.misfit + q)
        top, bot = lo - pad, hi + pad
        if bot - top > spec.get("max_px", 120):
            out.append({"x": x, "y": None, "px": [c, ctr],
                        "note": f"line fused with others over {bot - top:.0f} px: unreadable"})
            continue
        y1, y2 = Y.val(top), Y.val(bot)
        out.append({"x": x, "y": float(Y.val(ctr)), "lo": float(min(y1, y2)), "hi": float(max(y1, y2)),
                    "px": [c, float(ctr)], "px_lo": float(top), "px_hi": float(bot),
                    "note": f"{kind} run; calibration misfit {mis:.1f} px"})
    return out
