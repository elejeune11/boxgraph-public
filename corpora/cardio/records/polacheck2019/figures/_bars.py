"""Shared reader for the bar charts of Fig. 9e (p. 27) and Fig. 11b, 11d (p. 28): grey bars (and,
in Fig. 11b, black bars) with s.e.m. error bars, and in Figs. 9e and 11d the individual devices
plotted as filled black dots over the bars.

Everything comes from the image:
- ink is a pixel darker than 100 (of 255); bar fill is grey, 130-200;
- the y axis is the leftmost run of columns whose ink covers 40% of the crop height, the x axis
  the lowest run of rows whose ink covers 40% of the crop width;
- y ticks are the short marks left of the y axis (ink in the columns 2-12 px left of it); the
  x axis line extends left of the y axis and is the 0 tick. Tick rows are matched from the
  bottom to the labels printed on the axis (passed by the reading file; None marks an unlabelled
  tick, used only to check the count); a straight line is fitted to the labelled ticks and its
  largest misfit (px) widens every interval. The printed axis factor (e.g. "x 10^6" in the axis
  title) is applied as `scale`.

Bars: along the row 6 px above the x axis, runs of non-white pixels right of the y axis wider than
60 px are bars, numbered from the left; a bar whose run is mostly ink is a black bar.
Bar value: in the columns at `frac` and 1 - `frac` of the bar width (clear of the error-bar stem
and the dots), for a grey bar the grey fill is followed up from the x axis to its top and the
black outline just above it is the bar top (its centre is the value); for a black bar the top of the solid ink run from the
axis is the outer edge of its outline, so half the outline width (measured on the grey bars) is
added. Interval: half the outline width + 2 px + the misfit.

Error bars: the stem is the thin ink run nearest the bar centre just above the bar. Following the
stem up (and, in a grey bar, down) with gaps of up to 2 px allowed, the caps are the rows whose
horizontal ink run through the stem is wider than `min_cap` px and narrower than 80% of the bar (so
neither a dot nor the bar outline counts); the topmost band above the bar is the upper cap, the
lowest band inside the bar the lower cap. A cap's value is its centre, its interval half its
thickness + 2 px + the misfit. In a black bar the lower half is hidden and taken as the mirror of
the upper; the note says so.

Dots: the ink is opened with a square of `open_px` px (removing lines, caps, outlines, axes and
text strokes), connected components with at least 40% of the median component area are dots, each
at its centroid, assigned to the bar whose columns (widened by 40 px) contain it. Interval: 3 px +
the misfit (the centroid of an opened disc that a cap or stem crosses moves by less than that).
"""

import numpy as np
from scipy import ndimage

INK = 100
GREY = (130, 200)


def _runs(v):
    d = np.diff(np.concatenate([[0], np.asarray(v, int), [0]]))
    return list(zip(np.flatnonzero(d == 1).tolist(), np.flatnonzero(d == -1).tolist()))


def calibrate(image, labels):
    img = np.asarray(image)[..., :3].astype(float)
    g = img.mean(axis=2)
    ink = g < INK
    grey = (g > GREY[0]) & (g < GREY[1])
    H, W = ink.shape
    ya0, ya1 = _runs(ink.sum(axis=0) >= 0.4 * H)[0]
    xa0, xa1 = _runs(ink.sum(axis=1) >= 0.4 * W)[-1]
    band = ink[:, max(ya0 - 12, 0): ya0 - 2].any(axis=1)
    band[xa1 + 3:] = False
    ticks = sorted([(a + b - 1) / 2.0 for a, b in _runs(band) if b - a < 40], reverse=True)
    if len(ticks) != len(labels):
        raise RuntimeError(f"expected {len(labels)} y ticks, found {len(ticks)}: {ticks}")
    p = np.array([t for t, lab in zip(ticks, labels) if lab is not None])
    v = np.array([lab for lab in labels if lab is not None], float)
    b, a = np.polyfit(p, v, 1)
    mis = float(np.max(np.abs((v - (a + b * p)) / b)))
    row = xa0 - 6
    bars = []
    for s, e in _runs(ink[row] | grey[row]):
        if s > ya1 + 3 and e - s > 60:
            bars.append({"c0": s, "c1": e, "filled": bool(ink[row, s:e].mean() > 0.8)})
    cal = dict(g=g, ink=ink, grey=grey, a=a, b=b, mis=mis, xa0=xa0, xa1=xa1, ya1=ya1,
               top=int(min(ticks)), bars=bars, nt=len(ticks))
    lws = []
    for bb in bars:
        if not bb["filled"]:
            for f in (0.1, 0.9):
                col = int(round(bb["c0"] + f * (bb["c1"] - bb["c0"])))
                t, gt = _grey_top(cal, col)
                lws.append(gt - t)
    cal["lw"] = float(np.median(lws)) if lws else 8.0
    return cal


def _grey_top(cal, col):
    """Top row of the outline above the bar's grey fill in column `col`, and the fill's top row.
    The fill is followed up from the x axis without gaps, so the grey anti-aliased rim of a dot
    or a legend box above the bar is never taken for the fill."""
    grey, ink = cal["grey"], cal["ink"]
    r = cal["xa0"] - 1
    while r > cal["top"] and not grey[r, col]:
        r -= 1
    while r > cal["top"] and grey[r - 1, col]:
        r -= 1
    gt = r
    r = gt - 1
    while r > 0 and ink[r, col]:
        r -= 1
    return r + 1, gt


def _solid_top(cal, col):
    ink = cal["ink"]
    r = cal["xa0"] - 1
    while r > 0 and ink[r, col]:
        r -= 1
    return r + 1


def bar_top(cal, k, frac):
    bb = cal["bars"][k]
    w = bb["c1"] - bb["c0"]
    tops = []
    for f in (frac, 1 - frac):
        col = int(round(bb["c0"] + f * w))
        if bb["filled"]:
            tops.append(_solid_top(cal, col) + cal["lw"] / 2.0)
        else:
            t, gt = _grey_top(cal, col)
            tops.append((t + gt - 1) / 2.0)
    return float(np.mean(tops)), abs(tops[0] - tops[1])


def _walk(ink, col, start, step, gap=2):
    r, last, miss = start, start, 0
    while 0 < r < ink.shape[0] - 1:
        if ink[r, col] or ink[r, col - 1] or ink[r, col + 1]:
            last, miss = r, 0
        else:
            miss += 1
            if miss > gap:
                break
        r += step
    return last


def _cap_bands(cal, col, r0, r1, wmax, min_cap):
    ink = cal["ink"]
    rows = []
    for r in range(min(r0, r1), max(r0, r1) + 1):
        for s, e in _runs(ink[r]):
            if s <= col < e and min_cap < e - s < wmax:
                rows.append(r)
    out, cur = [], []
    for r in rows:
        if cur and r != cur[-1] + 1:
            out.append(cur)
            cur = []
        cur.append(r)
    if cur:
        out.append(cur)
    return [(c[0], c[-1]) for c in out]


def error_bar(cal, k, edge, min_cap):
    ink = cal["ink"]
    bb = cal["bars"][k]
    w = bb["c1"] - bb["c0"]
    mid = (bb["c0"] + bb["c1"]) / 2.0
    probe = int(edge - cal["lw"] - 6)
    cands = [((s + e - 1) / 2.0, e - s) for s, e in _runs(ink[probe, bb["c0"]: bb["c1"]]) if e - s < 20]
    if not cands:
        return None
    sc = int(round(min(cands, key=lambda c: abs(c[0] + bb["c0"] - mid))[0] + bb["c0"]))
    top_end = _walk(ink, sc, probe, -1)
    ups = _cap_bands(cal, sc, top_end, probe, 0.8 * w, min_cap)
    if not ups:
        return None
    u = ups[0]
    res = {"sc": sc, "up": (u[0] + u[1]) / 2.0, "up_t": u[1] - u[0] + 1, "lo": None}
    if not bb["filled"]:
        start = int(edge + cal["lw"] + 2)
        bot_end = _walk(ink, sc, start, +1)
        los = _cap_bands(cal, sc, start, bot_end, 0.8 * w, min_cap)
        if los:
            lo = los[-1]
            res["lo"] = (lo[0] + lo[1]) / 2.0
            res["lo_t"] = lo[1] - lo[0] + 1
    return res


def read_bars(image, at, labels, scale=1.0, frac=0.1, min_cap=15):
    cal = calibrate(image, labels)
    a, b, mis = cal["a"], cal["b"], cal["mis"]

    def val(r):
        return (a + b * r) * scale

    out = []
    for x in at:
        k = int(round(x)) - 1
        bb = cal["bars"][k]
        edge, spread = bar_top(cal, k, frac)
        tol = cal["lw"] / 2.0 + 2 + mis + spread / 2.0
        y = val(edge)
        lo, hi = sorted([val(edge + tol), val(edge - tol)])
        d = {"x": x, "y": y, "lo": lo, "hi": hi, "px": [(bb["c0"] + bb["c1"]) / 2.0, edge]}
        note = (f"bar {k + 1} from the left ({'black' if bb['filled'] else 'grey'}); top at row {edge:.1f}; "
                f"{cal['nt']} y ticks, misfit {mis:.2f} px; outline {cal['lw']:.1f} px")
        eb = error_bar(cal, k, edge, min_cap)
        if eb is None:
            d["note"] = note + "; no error bar found (an error bar hidden in the bar outline is at most the outline)"
            d.update({"bar_lo": lo, "bar_hi": hi, "bar_lo_outer": lo, "bar_hi_outer": hi})
        else:
            ut = eb["up_t"] / 2.0 + 2 + mis
            up = val(eb["up"])
            if eb["lo"] is not None:
                lt = eb["lo_t"] / 2.0 + 2 + mis
                down = val(eb["lo"])
                down_outer = val(eb["lo"] + lt)
                how = f"upper cap at row {eb['up']:.1f}, lower cap at row {eb['lo']:.1f}"
                px_hi = eb["lo"]
            else:
                down = 2 * y - up
                down_outer = 2 * y - val(eb["up"] - ut)
                how = f"upper cap at row {eb['up']:.1f}; lower half hidden in the black bar, taken as the mirror of the upper"
                px_hi = 2 * edge - eb["up"]
            d.update({"bar_hi": up, "bar_lo": down, "bar_hi_outer": val(eb["up"] - ut),
                      "bar_lo_outer": min(down_outer, down), "px_lo": eb["up"], "px_hi": px_hi,
                      "note": note + "; stem at column " + str(eb["sc"]) + "; " + how})
        out.append(d)
    return out


def read_sem(image, at, labels, scale=1.0, frac=0.1, min_cap=15):
    """The drawn s.e.m. of each bar: its upper cap minus its top, from read_bars. The interval adds
    the cap's and the top's own intervals. A bar without a visible error bar is hidden in its own
    outline: its s.e.m. is reported as 0, at most the half-width of the bar top's interval."""
    out = []
    for d in read_bars(image, at, labels, scale=scale, frac=frac, min_cap=min_cap):
        if "px_lo" not in d:
            out.append({"x": d["x"], "y": 0.0, "lo": 0.0, "hi": d["hi"] - d["y"], "px": d["px"],
                        "note": "error bar hidden in the bar outline: s.e.m. at most the outline; " + d["note"]})
            continue
        s = d["bar_hi"] - d["y"]
        uc = d["bar_hi_outer"] - d["bar_hi"]
        out.append({"x": d["x"], "y": s, "lo": s - uc - (d["hi"] - d["y"]), "hi": s + uc + (d["y"] - d["lo"]),
                    "px": [d["px"][0], d["px_lo"]],
                    "note": "upper cap minus bar top; " + d["note"]})
    return out


def read_dots(image, labels, scale=1.0, open_px=29):
    cal = calibrate(image, labels)
    a, b, mis = cal["a"], cal["b"], cal["mis"]
    ink = cal["ink"].copy()
    ink[:, : cal["ya1"] + 3] = False
    ink[: cal["top"] - 60] = False
    ink[cal["xa1"] + 40:] = False
    op = ndimage.binary_opening(ink, structure=np.ones((open_px, open_px), bool))
    lab, n = ndimage.label(op)
    if n == 0:
        return []
    idx = list(range(1, n + 1))
    areas = np.array(ndimage.sum(op, lab, idx))
    cents = ndimage.center_of_mass(op, lab, idx)
    keep = areas >= 0.4 * np.median(areas)
    out = []
    for (r, c), ar, kp in zip(cents, areas, keep):
        if not kp:
            continue
        k = None
        for i, bb in enumerate(cal["bars"]):
            if bb["c0"] - 40 <= c <= bb["c1"] + 40:
                k = i
        if k is None:
            continue
        tol = 3 + mis
        y = (a + b * r) * scale
        lo, hi = sorted([(a + b * (r + tol)) * scale, (a + b * (r - tol)) * scale])
        out.append({"x": float(k + 1), "y": float(y), "lo": float(lo), "hi": float(hi), "px": [float(c), float(r)],
                    "note": f"dot over bar {k + 1}, centroid ({c:.1f}, {r:.1f}), opened area {ar:.0f} px; "
                            f"{cal['nt']} y ticks, misfit {mis:.2f} px"})
    out.sort(key=lambda d: (d["x"], -d["y"]))
    return out
