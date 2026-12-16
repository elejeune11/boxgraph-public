"""Shared reading code for Fig. 12 (PDF p. 18): the six HH voltage traces for current steps of
-5, -10, -50, -100, -200 and -400 uA/cm2 (top to bottom), rendered at 600 dpi.

Everything comes from the image:
- ink: gray < 128;
- time axis: the horizontal axis line is the lowest band of rows more than half dark; its ticks hang
  below it; the runs of tick columns (ink in more than 15 of the 30 rows below the line) are
  matched in order to the printed labels 0, 20, 40, 60 ms and fitted by a straight line;
- voltage scale: the bracket left of the top trace, labelled -100 (top) and 0 (bottom) mV: the
  longest vertical ink run left of the t = 0 tick. Its arms are taken at half the bar width inside
  the run's ends. The paper draws one scale bar; it is used for all six traces (same scale);
- each trace is one connected ink component spanning more than 80% of the time axis (the axis
  line itself is left out); the six are ordered top to bottom;
- each trace's V = 0 is where it starts at t = 0 (the steps begin at t = 0 from rest): the centre
  of the line at its first column (bottom of the ink there less half the line width, since a
  depolarizing trace leaves upward). For the top trace this is checked against the bracket's 0
  arm, and the disagreement widens every interval;
- at each time asked, the rows of the trace's component in the column (+-1) form one run; its
  centre is the value. Interval: |run - line width|/2 + 1.5 px, plus the zero-level uncertainty,
  plus the local slope times the x misfit. A run taller than 4 line widths is a near-vertical
  stroke, and the value is not read there.
V follows the figure's own convention (Hodgkin and Huxley's: depolarization negative, upward).
"""

import numpy as np
from scipy import ndimage

X_LABELS = [0.0, 20.0, 40.0, 60.0]


def _runs(v):
    d = np.diff(np.concatenate([[0], np.asarray(v, int), [0]]))
    return list(zip(np.flatnonzero(d == 1).tolist(), np.flatnonzero(d == -1).tolist()))


def calibrate(image):
    g = image[..., :3].astype(float).mean(axis=2)
    ink = g < 128
    H, W = ink.shape
    # time axis line and ticks
    band = [r for r in range(H) if ink[r].mean() > 0.5]
    if not band:
        raise RuntimeError("no axis line")
    ax_rows = _runs(np.isin(np.arange(H), band))[-1]  # the lowest band (flat trace tails are higher)
    below = ink[ax_rows[1]: ax_rows[1] + 30].sum(axis=0)
    ticks = [(a + b - 1) / 2.0 for a, b in _runs(below > 15)]
    if len(ticks) != len(X_LABELS):
        raise RuntimeError(f"time ticks {ticks}")
    xb, xa = np.polyfit(ticks, X_LABELS, 1)
    xmis = float(np.max(np.abs((np.array(X_LABELS) - (xa + xb * np.array(ticks))) / xb)))
    # voltage bracket: longest vertical run left of the t = 0 tick
    best = None
    for c in range(0, int(ticks[0]) - 20):
        for a, b in _runs(ink[: ax_rows[0], c]):
            if best is None or b - a > best[1] - best[0]:
                best = (a, b, c)
    a, b, c = best
    bar = [cc for cc in range(max(c - 15, 0), c + 15) if any(bb - aa > 0.8 * (b - a) for aa, bb in _runs(ink[: ax_rows[0], cc]))]
    w = len(bar)
    top, bot = a + w / 2.0, b - 1 - w / 2.0
    mv_per_px = 100.0 / (bot - top)
    # traces
    lab, n = ndimage.label(ink)
    objs = ndimage.find_objects(lab)
    span = ticks[-1] - ticks[0]
    traces = []
    for i, sl in enumerate(objs, start=1):
        rs, cs = sl
        if cs.stop - cs.start < 0.8 * span:
            continue
        if rs.start <= ax_rows[0] + 1 and rs.stop >= ax_rows[0]:
            continue  # the axis line
        rows, cols = np.nonzero(lab[sl] == i)
        traces.append((float(rows.mean()) + rs.start, i, sl))
    traces.sort()
    if len(traces) != 6:
        raise RuntimeError(f"{len(traces)} traces found")
    return dict(lab=lab, ticks=ticks, xa=xa, xb=xb, xmis=max(xmis, 0.5), top=top, bot=bot,
                mv=mv_per_px, bar_w=w, traces=traces)


def _col_runs(m, c):
    rows = np.flatnonzero(m[:, max(c - 1, 0): c + 2].any(axis=1))
    if not len(rows):
        return []
    return _runs(np.isin(np.arange(m.shape[0]), rows))


def read_trace(image, at, k):
    cal = calibrate(image)
    _, i, sl = cal["traces"][k]
    m = cal["lab"] == i
    cs = np.flatnonzero(m.any(axis=0))
    c_first, c_last = int(cs.min()), int(cs.max())
    # line width: median height of single short runs
    hs = []
    for c in range(c_first + 5, c_last - 5, 5):
        rr = _col_runs(m, c)
        if len(rr) == 1 and rr[0][1] - rr[0][0] < 40:
            hs.append(rr[0][1] - rr[0][0])
    lw = float(np.median(hs))
    # zero level: centre of the line where the trace starts
    c0 = c_first + int(round(lw / 2))
    rr = _col_runs(m, c0)
    zero = rr[-1][1] - 1 - lw / 2.0
    zero_err = 2.0
    top_note = ""
    if k == 0:
        d0 = abs(zero - cal["bot"])
        zero_err += d0
        top_note = f"; start vs bracket 0 arm {d0:.1f} px"
    else:
        _, i0, _ = cal["traces"][0]
        m0 = cal["lab"] == i0
        cs0 = np.flatnonzero(m0.any(axis=0))
        rr0 = _col_runs(m0, int(cs0.min()) + int(round(lw / 2)))
        zero_err += abs(rr0[-1][1] - 1 - lw / 2.0 - cal["bot"])
    t_first = cal["xa"] + cal["xb"] * c_first
    out = []
    for t in at:
        t = float(t)
        col = (t - cal["xa"]) / cal["xb"]
        c = int(round(col))
        if c < c_first or c > c_last:
            out.append({"x": t, "y": None, "note": "outside the drawn trace"})
            continue
        runs = _col_runs(m, c)
        if len(runs) != 1:
            out.append({"x": t, "y": None, "note": f"{len(runs)} runs of this trace in the column"})
            continue
        a, b = runs[0]
        if b - a > 4 * lw:
            out.append({"x": t, "y": None, "note": f"run {b - a} px: a near-vertical stroke"})
            continue
        row = (a + b - 1) / 2.0
        nb = []
        for kk in (c - 8, c + 8):
            r2 = _col_runs(m, kk)
            if len(r2) == 1:
                nb.append((r2[0][0] + r2[0][1] - 1) / 2.0)
        slope = abs(nb[1] - nb[0]) / 16.0 if len(nb) == 2 else 0.0
        e = abs(lw - (b - a)) / 2.0 + 1.5 + zero_err + slope * cal["xmis"]
        v = (row - zero) * cal["mv"]
        out.append({"x": t, "y": v, "lo": v - e * cal["mv"], "hi": v + e * cal["mv"], "px": [col, row],
                    "px_lo": row - e, "px_hi": row + e,
                    "note": f"run {b - a} px; line {lw:.0f} px; {cal['mv']:.4f} mV/px; trace starts at t = {t_first:.2f} ms; x misfit {cal['xmis']:.1f} px{top_note}"})
    return out
