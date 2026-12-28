"""Shared helpers for the figure readings of bezanilla1977. All figures are black and white line art, scanned at about
300 dpi, so one scanned pixel is about 4 px of the 1200-dpi crops.

Positions given as numbers here and in the reading files (ticks, markers, places on a curve) are seeds in pixels of the
crop, chosen by eye; each is refined on the image. The only values typed in are the printed axis and scale-bar labels.
"""
import numpy as np
from scipy.signal import fftconvolve


def dark(image):
    g = np.asarray(image).astype(float)
    if g.ndim == 3:
        g = g[..., :3].mean(axis=2)
    return g < 128


def runs(v):
    """(first, last) of each dark run of a line of pixels."""
    d = np.diff(np.concatenate([[0], v.astype(np.int8), [0]]))
    return list(zip(np.nonzero(d == 1)[0], np.nonzero(d == -1)[0] - 1))


# ---------------------------------------------------------------- axes

def tick_rows(d, cols, seeds, reach=26):
    """Centre row of each tick of a vertical axis: rows near the seed that are dark over the columns `cols`."""
    out = []
    for s in seeds:
        rr = [r for r in range(int(s) - reach, int(s) + reach + 1) if d[r, cols[0]:cols[1]].mean() > 0.9]
        if not rr:
            raise ValueError("no tick near row %s" % s)
        out.append((rr[0] + rr[-1]) / 2.0)
    return out


def tick_cols(d, rows, seeds, reach=26):
    return tick_rows(d.T, rows, seeds, reach)


def fit(px, labels):
    """value = a px + b by least squares; also the largest residual in px."""
    a, b = np.polyfit(px, labels, 1)
    return a, b, float(np.max(np.abs((np.polyval([a, b], px) - np.asarray(labels, float)) / a)))


def axes(d, yt, xt):
    """yt, xt: (columns or rows a tick covers, seeds, labels)."""
    ay, by, my = fit(tick_rows(d, yt[0], yt[1]), yt[2])
    ax, bx, mx = fit(tick_cols(d, xt[0], xt[1]), xt[2])
    return {"fx": lambda c: ax * c + bx, "fy": lambda r: ay * r + by, "col": lambda x: (x - bx) / ax,
            "ax": ax, "ay": ay, "mx": mx, "my": my}


def point(cal, c, r, err, note):
    lo, hi = sorted((cal["fy"](r - err), cal["fy"](r + err)))
    return {"x": float(cal["fx"](c)), "y": float(cal["fy"](r)), "lo": float(lo), "hi": float(hi), "px": [float(c), float(r)],
            "px_lo": float(r - err), "px_hi": float(r + err), "note": note}


# ---------------------------------------------------------------- markers

def marker(d, seed, kind, radius, stroke=8, reach=16, half=None):
    """Refine a marker centre (and size, +-3 px) by template: 'open' and 'square' = dark outline, light inside;
    'filled' and 'fsquare' = dark inside, light just outside; 'rim' = dark outline only (half-filled circles).
    `half` = 'upper' or 'lower' uses only the half that shows where markers overlap."""
    R = radius + 12
    y, x = np.mgrid[-R:R + 1, -R:R + 1]
    sq = kind in ("square", "fsquare")
    q = np.maximum(abs(x), abs(y)) if sq else np.hypot(x, y)
    keep = np.ones_like(q, bool) if half is None else (y <= -2 if half == "upper" else y >= 2)
    r0, c0 = int(seed[1]), int(seed[0])
    patch = d[r0 - reach - R:r0 + reach + R + 1, c0 - reach - R:c0 + reach + R + 1].astype(float)

    def mean_under(mask):  # mean darkness under the mask, for every shift within reach
        return fftconvolve(patch, mask[::-1, ::-1].astype(float), mode="valid") / mask.sum()

    best = (-9, 0, 0, 0)
    for rad in range(radius - 3, radius + 4):
        if kind in ("filled", "fsquare"):
            plus, minus = keep & (q <= rad), keep & (q > rad + 2) & (q <= rad + 8)
        else:
            plus, minus = keep & (abs(q - rad) <= stroke / 2.0 - 1), keep & (q < rad - stroke / 2.0 - 2)
        s = mean_under(plus) - (0 if kind == "rim" else mean_under(minus))
        top = s.max()
        if top > best[0] + 1e-9:
            rr, cc = np.nonzero(s > top - 1e-9)
            best = (float(top), c0 - reach + cc.mean(), r0 - reach + rr.mean(), rad)
    return float(best[1]), float(best[2]), best[3], best[0]


def markers(d, cal, seeds, kind, radius, what, centre=4.0, **kw):
    out = []
    for s in seeds:
        k = dict(kw)
        kd = kind
        if len(s) > 2:
            if s[2] in ("upper", "lower"):
                k["half"] = s[2]
            else:
                kd = s[2]
        c, r, rad, score = marker(d, s, kd, radius, **k)
        err = centre + cal["my"] + (4 if len(s) > 2 else 0)
        out.append(point(cal, c, r, err, "%s; centre +-%.0f px, axis misfit %.1f px%s; match %.2f" % (
            what, centre, cal["my"], ", partly hidden +4 px" if len(s) > 2 else "", score)))
    return out


# ---------------------------------------------------------------- curves

def follow(d, seed, c_lo, c_hi, jump=14, gap=60):
    """Follow a stroke column by column both ways from a seed on it. In each column the dark run nearest the predicted
    row (last row plus recent slope) is taken; at most `gap` columns without one are crossed. Returns arrays of columns,
    centre rows, and the first and last row of each dark run."""
    got = {}
    for step in (1, -1):
        c, hist = int(seed[0]), [(int(seed[0]), float(seed[1]))]
        miss = 0
        while c_lo <= c <= c_hi and miss <= gap:
            tail = hist[-24:]
            slope = 0.0
            if len(tail) > 8:
                t = np.array(tail)
                u = t[:, 0] - t[:, 0].mean()
                slope = float((u * t[:, 1]).sum() / (u * u).sum())
            pred = hist[-1][1] + slope * (c - hist[-1][0])
            rr = runs(d[:, c])
            best = None
            for a, b in rr:
                dist = 0 if a <= pred <= b else min(abs(a - pred), abs(b - pred))
                if best is None or dist < best[0]:
                    best = (dist, a, b)
            if best and best[0] <= jump + abs(slope) * 3:
                a, b = best[1:]
                thick = 26 * np.hypot(1, slope) + 20
                m = (a + b) / 2.0
                if b - a > thick and len(tail) > 8:  # another stroke joins: stay on the predicted path
                    m = min(max(pred, a + 6), b - 6)
                got[c] = (m, a, b)
                hist.append((c, m))
                miss = 0
            else:
                miss += 1
            c += step
    cs = np.array(sorted(got))
    return cs, np.array([got[c][0] for c in cs]), np.array([got[c][1] for c in cs]), np.array([got[c][2] for c in cs])


def join(parts):
    """Pieces of one curve, each followed from its own seed, put end to end."""
    return tuple(np.concatenate(k) for k in zip(*parts))


def read_curve(tr, cal, xs, what, dx=4.0, stroke=14.0, base=4.0, zero_px=2.0, inside=False):
    """Values of a followed curve at positions xs. Half interval in px: `base` for the centre of the stroke, `zero_px` for the
    zero line or axis, and the slope times `dx` (px of doubt along x). Where the stroke is clearly thicker than one line
    at that slope, two curves are drawn over each other: the value is the middle of the joint stroke and the interval
    covers all of it. `inside` says so of a curve drawn over another all the way."""
    cs, rs, ra, rb = tr
    out = []
    for x in xs:
        c = cal["col"](x)
        near = abs(cs - c) <= 10
        if near.sum() < 12:
            out.append({"x": x, "y": None, "note": "no stroke of this curve to read here"})
            continue
        s, b = np.polyfit(cs[near] - c, rs[near], 1)
        lo, hi = float(np.median(ra[near])), float(np.median(rb[near]))
        extra = (hi - lo) / 2.0 - stroke / 2.0 * np.hypot(1, s) - 3
        err = float(np.hypot(np.hypot(base, zero_px), s * dx))
        merged = inside or extra > 8
        if merged:
            b, err = (lo + hi) / 2.0, max(err, (hi - lo) / 2.0)
        p = point(cal, c, b, err, "%s; +-%.0f px%s" % (what, err, " (joint stroke of two curves)" if merged else ""))
        p["x"] = x
        out.append(p)
    return out
