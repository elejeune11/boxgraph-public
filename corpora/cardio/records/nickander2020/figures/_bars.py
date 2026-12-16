"""Shared reader for the vertical bar charts of Figs. 3 and 5 (white and black bars, each with an
upper one-SD error bar: a vertical stem from the bar top ending in a horizontal cap).

Calibration, from the image:
- ink is any pixel darker than mid-grey;
- the y axis is the leftmost run of columns whose ink covers at least 60% of the crop height; the
  x axis is the lowest run of rows whose ink covers at least 50% of the crop width;
- the y ticks are the short horizontal marks just left of the y axis (rows with ink in any of the
  columns 2-12 px left of it; the tick labels stand further left); the x axis itself extends left of the y axis as the 0 tick when the
  number of marks found is one short. The tick rows are matched in order from the bottom to the
  labels printed on the axis (passed by the reading file), a straight line is fitted, and its
  largest misfit (px) widens every interval.

Bars: along the row 30 px above the x axis, ink runs right of the y axis. A run wider than 100 px
is a black bar; narrow runs (the outlines of a white bar) are paired in order, left and right
outline. Bars are numbered from the left.

Bar value: at the columns at 25% and 75% of the bar's width (clear of the error-bar stem), the ink
run reached by scanning up from the x axis: for a white bar, the first ink above the axis is its top
outline, whose centre is the value; for a black bar, the top of the solid ink is the outer edge of
its outline, so half the outline width (measured on a white bar of the same panel) is added. The
interval is half the outline width + 2 px + the calibration misfit.

Error bar: the stem is the ink in the 40 rows above the bar top within the middle half of the bar;
following the stem column upward, the ink ends at the top of the cap; the cap's thickness is the
ink run in the column 10 px beside the stem's edge at that height; the cap centre is the SD end.
The lower half of the error bar is not drawn (or hidden in a black bar) and is taken as the mirror
of the upper. The SD itself (cap centre minus bar value) is returned by read_sd.
"""

import numpy as np

INK = 128


def _runs(v):
    d = np.diff(np.concatenate([[0], np.asarray(v, int), [0]]))
    return list(zip(np.flatnonzero(d == 1).tolist(), np.flatnonzero(d == -1).tolist()))


def calibrate(image, labels):
    img = np.asarray(image)[..., :3].astype(float)
    ink = img.mean(axis=2) < INK
    H, W = ink.shape
    cs = ink.sum(axis=0)
    ya0, ya1 = _runs(cs >= 0.6 * H)[0]
    rs = ink.sum(axis=1)
    xa0, xa1 = _runs(rs >= 0.5 * W)[-1]
    band = ink[:, max(ya0 - 12, 0): ya0 - 2].any(axis=1)
    band[xa0 - 3:] = False
    ticks = [(a + b - 1) / 2.0 for a, b in _runs(band) if b - a < 40]
    ticks = sorted(ticks, reverse=True)  # from the bottom
    if len(ticks) == len(labels) - 1:
        ticks = [(xa0 + xa1 - 1) / 2.0] + ticks
    if len(ticks) != len(labels):
        raise RuntimeError(f"expected {len(labels)} y ticks, found {len(ticks)}: {ticks}")
    p = np.array(ticks)
    v = np.array(labels, float)
    b, a = np.polyfit(p, v, 1)
    mis = float(np.max(np.abs((v - (a + b * p)) / b)))
    # bars
    row = ink[xa0 - 30, ya1 + 5:]
    runs = [(s + ya1 + 5, e + ya1 + 5) for s, e in _runs(row)]
    bars, pend = [], None
    for s, e in runs:
        if e - s > 100:
            bars.append({"c0": s, "c1": e, "filled": True})
        elif pend is None:
            pend = (s, e)
        else:
            bars.append({"c0": pend[0], "c1": e, "filled": False, "lw": (pend[1] - pend[0] + e - s) / 2.0})
            pend = None
    lws = [bb["lw"] for bb in bars if not bb["filled"]]
    lw = float(np.mean(lws)) if lws else float(xa1 - xa0)
    return dict(ink=ink, a=a, b=b, mis=mis, xa0=xa0, xa1=xa1, ya1=ya1, bars=bars, lw=lw, nt=len(ticks))


def _top(ink, col, start):
    """Top and bottom rows of the first ink run met scanning up column `col` from row `start`."""
    r = start
    while r > 0 and not ink[r, col]:
        r -= 1
    bot = r
    while r > 0 and ink[r, col]:
        r -= 1
    return r + 1, bot


def _bar(cal, k):
    ink, lw = cal["ink"], cal["lw"]
    bb = cal["bars"][k]
    c0, c1 = bb["c0"], bb["c1"]
    w = c1 - c0
    tops = []
    for f in (0.25, 0.75):
        col = int(round(c0 + f * w))
        if bb["filled"]:
            t, _ = _top(ink, col, cal["xa0"] - 5)
            tops.append(t + lw / 2.0)
        else:
            t, bot = _top(ink, col, cal["xa0"] - 5)
            tops.append((t + bot) / 2.0)
    edge = float(np.mean(tops))
    # error-bar stem: ink in the 40 rows above the bar top, middle half of the bar
    t_out = int(min(tops) - lw)  # above the outline
    m0, m1 = int(c0 + 0.25 * w), int(c1 - 0.25 * w)
    win = ink[t_out - 40: t_out - 5, m0:m1].all(axis=0)
    st = _runs(win)
    if not st:
        return dict(edge=edge, cap=None, c0=c0, c1=c1)
    s, e = max(st, key=lambda r: r[1] - r[0])
    sc = m0 + (s + e - 1) // 2
    r = t_out - 5
    while r > 0 and ink[r, sc]:
        r -= 1
    captop = r + 1
    side = m0 + e + 10
    ct, cb = captop, captop
    while cb < ink.shape[0] - 1 and ink[cb + 1, side]:
        cb += 1
    if not ink[captop, side]:  # cap not found beside the stem: take its thickness as the outline width
        cb = captop + lw - 1
    cap = (ct + cb) / 2.0
    return dict(edge=edge, cap=cap, capw=cb - ct + 1, c0=c0, c1=c1, sc=sc)


def read_bars(image, at, labels, offset=0):
    cal = calibrate(image, labels)
    a, b = cal["a"], cal["b"]
    tol = cal["lw"] / 2.0 + 2 + cal["mis"]
    out = []
    for x in at:
        k = offset + int(round(x)) - 1
        r = _bar(cal, k)
        y = a + b * r["edge"]
        lo, hi = sorted([a + b * (r["edge"] + tol), a + b * (r["edge"] - tol)])
        d = {"x": x, "y": y, "lo": lo, "hi": hi, "px": [(r["c0"] + r["c1"]) / 2.0, r["edge"]]}
        note = (f"bar {k + 1} from the left ({'black' if cal['bars'][k]['filled'] else 'white'}); "
                f"{cal['nt']} y marks, misfit {cal['mis']:.2f} px; outline {cal['lw']:.1f} px")
        if r["cap"] is None:
            d["note"] = note + "; no error bar found"
        else:
            ctol = r["capw"] / 2.0 + 2 + cal["mis"]
            hi_end = a + b * r["cap"]
            outer = a + b * (r["cap"] - ctol)
            d.update({"bar_hi": hi_end, "bar_lo": 2 * y - hi_end,
                      "bar_hi_outer": max(outer, hi_end), "bar_lo_outer": y + lo - max(outer, hi_end),
                      "px_lo": r["cap"], "px_hi": r["edge"],
                      "note": note + f"; cap centre at row {r['cap']:.1f}; lower half of the error bar not drawn, taken as the mirror of the upper"})
        out.append(d)
    return out


def read_mean(image, at, labels, offset=0):
    """The bar values alone, with the reading's own precision (no error bar), for setting the bars
    against the means printed in the text."""
    keep = ("x", "y", "lo", "hi", "px", "note")
    return [{k: d[k] for k in keep if k in d} for d in read_bars(image, at, labels, offset)]


def read_sd(image, at, labels, offset=0):
    """The length of the upper error bar (cap centre minus bar value): the SD the bar shows."""
    cal = calibrate(image, labels)
    b = cal["b"]
    out = []
    for x in at:
        k = offset + int(round(x)) - 1
        r = _bar(cal, k)
        if r["cap"] is None:
            out.append({"x": x, "y": None, "note": f"bar {k + 1}: no error bar found"})
            continue
        tol = cal["lw"] / 2.0 + 2 + r["capw"] / 2.0 + 2 + 2 * cal["mis"]
        sd = b * (r["cap"] - r["edge"])
        out.append({"x": x, "y": sd, "lo": sd - abs(b) * tol, "hi": sd + abs(b) * tol,
                    "px": [r["sc"], r["cap"]],
                    "note": (f"bar {k + 1} from the left: error bar from row {r['edge']:.1f} (bar value) to "
                             f"row {r['cap']:.1f} (cap centre); {cal['nt']} y marks, misfit {cal['mis']:.2f} px")})
    return out
