"""The traces: Fig. 7 (measured gating current) and Fig. 8 (the model's curves)."""
import importlib.util
import os

import numpy as np

_s = importlib.util.spec_from_file_location("_common", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_common.py"))
C = importlib.util.module_from_spec(_s)
_s.loader.exec_module(C)


def _pt(x, y, lo, hi, c, r, r_lo, r_hi, note):
    return {"x": float(x), "y": float(y), "lo": float(lo), "hi": float(hi), "px": [float(c), float(r)],
            "px_lo": float(r_lo), "px_hi": float(r_hi), "note": note}


# ---- Fig. 7
def fig7(image, at):
    d = C.dark_mask(image)
    k = 3610 / 2156
    # the scale bars: 5 uA/cm2 (vertical) and 1 ms (horizontal)
    v = [C.nearest_run(d[:, c], 728 * k, 380 * k) for c in range(int(1036 * k), int(1046 * k), 2)]
    a, b = max(v, key=lambda q: q[1] - q[0])
    h = [C.nearest_run(d[r, :], 1272 * k, 400 * k) for r in range(int(918 * k), int(932 * k), 2)]
    e, f = max(h, key=lambda q: q[1] - q[0])
    per_uA, per_ms = (b - a) / 5.0, float(f - e)
    # the level before the step, and the step: where the trace leaves that level
    pre = [np.flatnonzero(d[int(1530 * k):int(1620 * k), c]).mean() + int(1530 * k) for c in range(int(130 * k), int(265 * k), 3)
           if d[int(1530 * k):int(1620 * k), c].any()]
    base, sd = float(np.mean(pre)), float(np.std(pre))
    c0 = 277 * k
    out = []
    for t in at:
        c = c0 + t * per_ms
        w = 0.03 * per_ms
        cen = []
        for q in range(int(c - w), int(c + w) + 1):
            rr = np.flatnonzero(d[int(1050 * k):int(1620 * k), q]) if q < d.shape[1] else []
            # below the scale bars' lettering only the trace is left
            if len(rr):
                cen.append(rr.mean() + int(1050 * k))
        if not cen:
            out.append({"x": t, "y": None, "note": "no dots within 0.03 ms"})
            continue
        r = float(np.median(cen))
        lo_r, hi_r = max(cen) + 6 + sd, min(cen) - 6 - sd
        g = lambda q: (base - q) / per_uA  # noqa: E731
        out.append(_pt(t, g(r), g(lo_r), g(hi_r), c, r, lo_r, hi_r,
                       "median of the dots within 0.03 ms; interval: their range, the stroke and the scatter of the level before the step"))
    return out


# ---- Fig. 8, steady state
def fig8_steady(image, at, which):
    d = C.dark_mask(image)
    ax = C.Axes(d, 1322, 157, (560, 1960), (200, 1280), [(1242, 0), (1978, 100)], [(157, 1.0), (737, 0.5)], y_zero=0.0, reach=(8, 18))
    out = []
    for V in at:
        c = int(round((V - ax.ax[1]) / ax.ax[0] + np.polyval(ax.v, 1000)))
        base = np.polyval(ax.h, c)
        rs = [q for q in C.runs(d[:int(base - ax.th / 2 - 3), c], min_len=5) if q[1] > 140]
        if which == "Q":
            rs = [q for q in rs if ax.y(c, (q[0] + q[1]) / 2) > 0.03]   # leave out f where it lies on the abscissa
            q = rs[-1] if V <= -60 else rs[0]      # left of -55 mV the arrow lies above Q; right of it Q is on top
        else:
            q = rs[1]                              # f lies under Q and, near 0 mV, above its own arrow
        r = (q[0] + q[1]) / 2
        half = (q[1] - q[0]) / 2
        e = min(half, 40) * 0.5 + 3 + ax.my
        out.append(_pt(V, ax.y(c, r), ax.y(c, r + e), ax.y(c, r - e), c, r, r + e, r - e,
                       "centre of the stroke; interval: half its vertical half-thickness, 3 px and %.1f px y-axis misfit; x-axis from two ticks" % ax.my))
    return out


# ---- Fig. 8, ionic and gating currents
K8 = 4420 / 2576


def _bar(d):
    """length in px of the 1 ms bar: the longest dark run of its rows"""
    k = K8
    H = []
    for r in range(int(480 * k), int(497 * k)):
        H += C.runs(d[r, int(960 * k):int(1480 * k)], min_len=100, gap=4)
    a, b = min(q[0] for q in H), max(q[1] for q in H)     # the bar is slightly tilted: its two ends over the rows
    return float(b - a)


def _split(d, c, lo, hi, stroke):
    """centres of the upper and lower curve in column c, and how far each may be off"""
    rs = [(a + lo, b + lo) for a, b in C.runs(d[lo:hi, c], min_len=5)]
    return rs


def _pick(rs, which, stroke, from_bottom):
    pair = (rs[-2:] if from_bottom else rs[:2])
    if len(pair) == 2:
        a, b = pair[0] if which == "upper" else pair[1]
        return (a + b) / 2, (b - a) / 4 + 3, ""
    a, b = pair[0]                                   # the two strokes have merged
    r = a + stroke / 2 if which == "upper" else b - stroke / 2
    return r, max(4.0, (b - a) / 2 - stroke / 2) + 3, "; the two curves touch here"


def fig8_ionic(image, at, pp):
    d = C.dark_mask(image)
    k, ms = K8, _bar(d)
    lo, hi = int(180 * k), int(655 * k)
    left = [c for c in range(int(50 * k), int(90 * k)) if C.runs(d[int(620 * k):hi, c])]
    c0 = left[0]
    zero = np.median([np.mean(C.runs(d[int(620 * k):hi, c])[-1]) + int(620 * k) for c in range(c0 + 4, c0 + 14)])
    end = np.median([np.mean(_split(d, c, lo, hi, 0)[0]) for c in range(int(1040 * k), int(1070 * k))])
    out = []
    for t in at:
        c = int(round(c0 + t * ms))
        r, e, why = _pick(_split(d, c, lo, hi, 0), "lower" if pp else "upper", 14, False)
        g = lambda q: (zero - q) / (zero - end)  # noqa: E731
        e += 3
        out.append(_pt(t, g(r), g(r + e), g(r - e), c, r, r + e, r - e,
                       "0 at the start of the traces, 1 at their common end; time from the start of the traces by the 1 ms bar" + why))
    return out


def fig8_gating(image, at, pp):
    d = C.dark_mask(image)
    k, ms = K8, _bar(d)
    lo, hi = int(30 * k), int(645 * k)
    c0 = next(c for c in range(int(1480 * k), int(1530 * k)) if C.runs(d[lo:hi, c]))
    zero = np.median([np.mean(_split(d, c, lo, hi, 0)[-1]) for c in range(int(2440 * k), int(2480 * k))])
    peak = min(np.mean(_split(d, c, lo, hi, 0)[-2]) for c in range(int(1566 * k), int(1600 * k)) if len(_split(d, c, lo, hi, 0)) >= 2)
    out = []
    for t in at:
        c = int(round(c0 + t * ms))
        before = t < 0.115                            # the traces cross at about 0.12 ms
        side = "lower" if pp == before else "upper"
        r, e, why = _pick(_split(d, c, lo, hi, 0), side, 9, True)
        g = lambda q: (zero - q) / (zero - peak)  # noqa: E731
        e += 3
        out.append(_pt(t, g(r), g(r + e), g(r - e), c, r, r + e, r - e,
                       "0 at the common end of the traces, 1 at the peak of the PP trace; time from the start of the traces by the 1 ms bar" + why))
    return out
