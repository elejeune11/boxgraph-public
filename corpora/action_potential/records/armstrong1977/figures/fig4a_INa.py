"""Fig. 4a (p. 7): the I_Na trace for the step from -70 to 0 mV, as a fraction of its peak, against time.

Ordinate: the longest vertical run in the left part; its ticks point right. The first is the unlabelled
zero tick (the trace before the step lies on it); 40, 120, 160 and 200 follow (the tick at 80 has no
stroke inside the axis). They are fitted by least squares, and only the row of zero is used:
fraction = (row - row of zero) / (row of the peak - row of zero).
Abscissa: the 2-ms bar above the panel gives the scale. No time zero is marked: it is taken where the
trace before the step ends (the trace resumes, still at zero, about 0.3 ms later).

Trace: the dots (OFF:ON) are found by opening with a disc and blanked. The rising limb and the steep part
of the decay are followed row by row, the rest column by column (centre of the stroke), with straight
lines across the blanked dots. A dot covers the lower side of the peak, so the peak row is the lowest
point of the stroke's upper edge plus half the stroke's thickness.

Interval: 5 px of stroke in y; the uncertainty of the zero and of the peak; and, in x, 5 px for the origin
and 4% of the time for the scale. The 4% is how much Fig. 4b's time axis, read against the same dots,
differs from the 2-ms bar (figures.md); it only widens the interval.
"""
import importlib.util
import os

import numpy as np

_s = importlib.util.spec_from_file_location("_common", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_common.py"))
C = importlib.util.module_from_spec(_s)
_s.loader.exec_module(C)

SCALE_DOUBT = 0.04
ORIGIN_PX = 5.0
STROKE_PX = 5.0
PEAK_PX = 6.0


def trace(image):
    d = C.dark_mask(image)
    _, r0, r1, _, right = C.vertical_axis(d, 200, 500)
    ticks = C.merge_close(C.ticks_vertical_axis(d, 0, right, r0, r1, "right"))
    if len(ticks) != 5:
        raise ValueError("expected 5 ticks, found %r" % ticks)
    a, b, misfit, _ = C.fit_axis(ticks, [0, 40, 120, 160, 200])
    zero = -b / a

    # the 2-ms bar: the longest horizontal run above the panel
    _, b0, b1, _, _ = C.horizontal_axis(d[:60], 0, 60)
    per_ms = (b1 - b0) / 2.0

    # the trace before the step: dark columns in the rows around zero, right of the axis ticks
    band = d[int(zero) - 15:int(zero) + 16, right + 60:right + 420].any(axis=0)
    origin = C.groups(np.nonzero(band)[0], gap=12)[0][-1] + right + 60

    # blank the dots
    clean = d.copy()
    yy, xx = np.mgrid[:d.shape[0], :d.shape[1]]
    dots = C.filled_markers(d, 19, (origin - 20, 150, 2500, 2700), 900, 6000)
    for m in dots:
        clean[(yy - m["r"]) ** 2 + (xx - m["c"]) ** 2 <= 34 ** 2] = False

    # peak, from the upper edge of the stroke
    flat = [g[-1] - g[0] + 1 for c in range(2300, 2600, 5)
            for g in C.groups(np.nonzero(clean[250:450, c])[0])]
    half = float(np.median(flat)) / 2.0
    cols = np.arange(720, 800)
    top = np.array([1600 + np.nonzero(d[1600:1900, c])[0][0] for c in cols])
    peak_r = top.max() + half
    peak_c = float(cols[top == top.max()].mean())

    path = []
    for r in range(int(zero) + 40, int(peak_r) - 40, 4):  # rising limb: the first stroke right of the origin
        g = C.groups(np.nonzero(clean[r, origin + 25:int(peak_c)])[0])
        if g:
            path.append((origin + 25 + (g[0][0] + g[0][-1]) / 2.0, r))
    path.append((peak_c, peak_r))
    last = peak_c
    for r in range(int(peak_r) - 40, 780, -4):  # steep decay: the stroke nearest the last one
        g = [origin + (q[0] + q[-1]) / 2.0 for q in C.groups(np.nonzero(clean[r, origin:1400])[0]) if len(q) >= 8]
        g = [c for c in g if c > peak_c and -12 <= c - last <= 60]
        if g:
            last = min(g, key=lambda c: abs(c - last))
            path.append((last, r))
    last_r = path[-1][1]
    for c in range(int(last) + 4, 2616, 4):  # the rest
        g = [100 + (q[0] + q[-1]) / 2.0 for q in C.groups(np.nonzero(clean[100:900, c])[0]) if len(q) >= 8]
        g = [r for r in g if abs(r - last_r) <= 60]
        if g:
            last_r = min(g, key=lambda r: abs(r - last_r))
            path.append((float(c), last_r))
    p = np.array(sorted(path))
    return {"c": p[:, 0], "r": p[:, 1], "zero": zero, "misfit": misfit, "per_ms": per_ms, "origin": float(origin),
            "peak": (peak_c, peak_r), "dots": dots, "ticks": ticks, "per_uA": 1.0 / a}


def read(image, at):
    t = trace(image)
    end = float(t["c"].max())
    span = t["peak"][1] - t["zero"]
    out = []
    for x in at:
        c = t["origin"] + x * t["per_ms"]
        if c > end or c < t["c"].min():
            out.append({"x": x, "y": None, "note": "outside the drawn trace"})
            continue
        r = float(np.interp(c, t["c"], t["r"]))
        dx = float(np.hypot(ORIGIN_PX, SCALE_DOUBT * x * t["per_ms"]))
        near = np.linspace(c - dx, c + dx, 41)
        rows = np.interp(near, t["c"], t["r"])
        y = (r - t["zero"]) / span
        err = np.hypot(STROKE_PX, np.hypot((1 - y) * t["misfit"], y * PEAK_PX))
        r_lo, r_hi = float(rows.min() - err), float(rows.max() + err)
        hidden = any(abs(c - m["c"]) < 34 and abs(r - m["r"]) < 40 for m in t["dots"])
        out.append({"x": x, "y": y, "lo": (r_lo - t["zero"]) / span, "hi": (r_hi - t["zero"]) / span,
                    "px": [c, r], "px_lo": r_lo, "px_hi": r_hi,
                    "note": "stroke centre; interval: %.0f px in x, %.1f px in y%s" % (
                        dx, err, "; next to or under a dot, interpolated" if hidden else "")})
    return out
