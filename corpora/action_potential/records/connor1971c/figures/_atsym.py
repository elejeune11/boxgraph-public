"""Reading a continuous curve at the times of a set of symbols (the paper's fits drawn over it), so
the two can be compared point by point.

The symbols are found first (their reading code); the curve is then read at each symbol's time.
A symbol drawn on the curve covers it there, so the curve is not read in the symbol's own columns:
it is read at t - d and t + d (d clear of the symbol) and interpolated linearly (in log10 when the
axis is logarithmic). The interval is the interpolated interval of the two readings, widened by
the chord's error at the midpoint, |f''| d^2 / 2, with f'' estimated from a third reading at
t - 3d. Symbols whose time the curve does not reach on both sides are left out (the comparison
uses the times present in both).
"""
from __future__ import annotations

import math


def read_at_symbols(read_curve, symbols, delta, log=False, tmin=None):
    f = (lambda v: math.log10(v)) if log else (lambda v: v)
    g = (lambda v: 10.0 ** v) if log else (lambda v: v)
    xs = [s["x"] for s in symbols if s.get("y") is not None and (tmin is None or s["x"] >= tmin)]
    if not xs:
        return []
    m = read_curve([x - delta for x in xs])
    p = read_curve([x + delta for x in xs])
    q = read_curve([x - 3 * delta for x in xs])
    out = []
    for x, a, b, c in zip(xs, m, p, q):
        if a.get("y") is None or b.get("y") is None or a["y"] <= 0 and log or b["y"] <= 0 and log:
            continue
        ya, yb = f(a["y"]), f(b["y"])
        y = (ya + yb) / 2
        half = ((f(a["hi"]) - f(a["lo"])) + (f(b["hi"]) - f(b["lo"]))) / 4
        if c.get("y") is not None and (not log or c["y"] > 0):
            d2 = (f(c["y"]) - 2 * ya + yb) / (2 * delta) ** 2
            half += abs(d2) * delta ** 2 / 2
        else:
            half += abs(yb - ya) / 2  # no curvature estimate: allow half the chord's rise
        col = (a["px"][0] + b["px"][0]) / 2
        row = (a["px"][1] + b["px"][1]) / 2
        out.append({"x": x, "y": g(y), "lo": g(y - half), "hi": g(y + half), "px": [col, row],
                    "note": f"interpolated between t = {x - delta:.1f} and {x + delta:.1f}; " + a.get("note", "")})
    return out
