"""Fig. 2(C): the two bars, 1 DOPC (black) and 2 DPPC (grey), with SD bars, on a broken y axis
(lower part 0-0.4, upper part 2-5 um^2/s).

Method (everything from the image; only the printed tick labels are typed in):
- the y axis is the leftmost column whose dark count is nearly the largest of the left part of the crop;
  its long dark runs are the two segments of the broken axis;
- ticks are the short dark marks just left of the axis; each is assigned to the segment it lies on and
  matched in order to that segment's labels (upper 5, 4, 3, 2; lower 0.4, 0.2, 0.0); each segment is
  fitted by its own straight line and its rms misfit goes into the interval;
- bars are the column runs that are filled (dark or grey) just above the x axis line; a bar's value is the
  median top of its fill in columns away from the error-bar stem, read on the segment that row lies in;
- the error bar is the dark stem above the bar's centre; its end is the middle of the cap (the dark run at
  the stem's top, read a little off the stem). The lower end lies inside the filled bar and is taken as
  the mirror of the upper end;
- the panel is a low-resolution raster: edges are blurred over ~1 source pixel (about 8 px here), so each
  interval is half that blur + 2 px + 2 x misfit.
"""
import numpy as np


def _runs(v):
    m = np.concatenate([[False], np.asarray(v, bool), [False]]).astype(int)
    d = np.diff(m)
    return list(zip(np.flatnonzero(d == 1), np.flatnonzero(d == -1) - 1))


def _groups(idx, gap=2):
    out = []
    for i in idx:
        if out and i - out[-1][-1] <= gap:
            out[-1].append(int(i))
        else:
            out.append([int(i)])
    return out


UPPER = [5, 4, 3, 2]
LOWER = [0.4, 0.2, 0.0]


def read(image, at):
    rgb = image[..., :3].astype(float)
    mx, mn = rgb.max(axis=2), rgb.min(axis=2)
    dk = (mx < 110) & (mx - mn < 40)
    fill = (mx < 200) & (mx - mn < 40)
    h, w = dk.shape
    cnt = dk[:, : w * 2 // 5].sum(axis=0)
    xa = int(np.flatnonzero(cnt >= 0.8 * cnt.max())[0])
    axcols = [c for c in range(xa, xa + 15) if cnt[c] >= 0.5 * cnt.max()]
    yl, yr = min(axcols), max(axcols)
    segs = [(a, b) for a, b in _runs(dk[:, xa]) if b - a > 0.15 * h]
    segs.sort()
    (ua, ub), (la, lb) = segs[0], segs[-1]
    # x axis: the long dark row run right of the axis near the bottom of the lower segment
    lens = {r: max([b - a for a, b in _runs(dk[r, yr + 1:])] or [0]) for r in range(lb - 30, min(h, lb + 30))}
    L = max(lens.values())
    xrows = [r for r, v in lens.items() if v >= 0.8 * L]
    xt, xb = min(xrows), max(xrows)
    # ticks are grey and anti-aliased (values ~100-165): any neutral pixel below 175 is tick ink
    ink = (mx < 175) & (mx - mn < 40)
    band = ink[:, max(0, yl - 10):yl]
    trows = np.flatnonzero(band.mean(axis=1) > 0.5)
    ticks = [float(np.mean(g)) for g in _groups(trows)]
    up = sorted(t for t in ticks if ua - 8 <= t <= ub + 8)
    lo = sorted(t for t in ticks if la - 8 <= t <= xb + 8)
    if len(up) != len(UPPER) or len(lo) != len(LOWER):
        raise RuntimeError(f"ticks: upper {up}, lower {lo}")
    fits = {}
    for name, rows, labs, a, b in (("upper", up, UPPER, ua, ub), ("lower", lo, LOWER, la, xb)):
        p = np.polyfit(labs, rows, 1)
        mis = float(np.sqrt(np.mean((np.polyval(p, labs) - np.array(rows)) ** 2)))
        fits[name] = (p, mis, a, b)

    def seg_of(row):
        return "upper" if row <= (ub + la) / 2 else "lower"

    def val(row):
        p, _, _, _ = fits[seg_of(row)]
        return float((row - p[1]) / p[0])

    blur = 4.0
    cols = np.flatnonzero(fill[xt - 8, :]) if xt > 8 else []
    cols = [c for c in cols if c > yr + 4]
    bars = [g for g in _groups(cols, gap=3) if len(g) > 40]
    out = []
    for i, g in enumerate(bars, 1):
        c0, c1 = g[0], g[-1]
        cw = c1 - c0
        cc = (c0 + c1) / 2
        inner = [c for c in range(c0 + cw // 8, c1 - cw // 8) if abs(c - cc) > cw / 6]
        tops = []
        for c in inner:
            rr = np.flatnonzero(fill[:xt - 2, c])
            if rr.size:
                tops.append(rr[0])
        top = float(np.median(tops))
        seg = seg_of(top)
        mis = fits[seg][1]
        tol = blur + 2 + 2 * mis
        y = val(top)
        a_, b_ = sorted([val(top + tol), val(top - tol)])
        res = {"x": i, "y": y, "lo": a_, "hi": b_, "px": [float(cc), top]}
        # the stem: dark columns just above the bar, nearest the centre
        bandr = dk[int(top) - 30:int(top) - 6, c0:c1 + 1]
        sc = np.flatnonzero(bandr.mean(axis=0) > 0.5) + c0
        if sc.size:
            sg = min(_groups(sc), key=lambda q: abs(np.mean(q) - cc))
            scol = slice(min(sg) - 1, max(sg) + 2)
            r = int(top) - 1
            gap = 0
            last = r
            while r > 0:
                if dk[r, scol].any():
                    last, gap = r, 0
                else:
                    gap += 1
                    if gap > 3:
                        break
                r -= 1
            # the cap: the dark run at the top, read a little off the stem
            oc = int(np.mean(sg) + max(12, cw * 0.12))
            capr = [(a, b) for a, b in _runs(dk[:, oc]) if a - 6 <= last <= b + 6]
            if capr:
                a, b = capr[0]
                cap = (a + b) / 2.0
                half = (b - a) / 2.0
            else:
                cap, half = float(last), 4.0
            e = tol + half
            res["bar_hi"] = val(cap)
            res["bar_hi_outer"] = val(cap - e)
            res["bar_lo"] = 2 * y - res["bar_hi"]
            res["bar_lo_outer"] = 2 * y - res["bar_hi_outer"]
            res["px_lo"] = float(cap)
            res["px_hi"] = float(2 * top - cap)
            res["note"] = (f"read on the {seg} part of the broken axis; lower end of the error bar inside "
                           "the filled bar: taken as the mirror of the upper")
        else:
            res["note"] = f"read on the {seg} part of the broken axis; no error-bar stem found"
        out.append(res)
    return out
