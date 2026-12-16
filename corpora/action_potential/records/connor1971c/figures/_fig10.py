"""Fig. 10 (p. 19): the prehyperpolarization test on a second neurone. A: recorded membrane voltage
(continuous line) and computed response (circles); C: the current stimulus (I = 0, then a
hyperpolarizing step, then a depolarizing step). Scale bars only: 15 mV and 250 msec in A,
10 nA in C. (B, the computed g_A, is not read: see figures.md.)

Calibration, from the image:
- panels: the left frame line is one column with three vertical segments, top to bottom A, B, C;
  each panel's rows are those of its segment;
- scales: in A, the vertical bar's length (top end to the centre of the horizontal bar) is 15 mV
  and the horizontal bar's length (left end to the centre of the vertical bar) is 250 msec; in C
  the vertical bar (the tallest vertical stroke in C right of the trace's depolarizing step,
  itself the tallest stroke) is 10 nA. Where along the other
  bar's thickness a bar ends is not defined: each scale is uncertain by (half that thickness +
  2 px) / length; the lone 10 nA bar by (its line width + 2 px) / length;
- time origin: the onset of the hyperpolarizing step in C (the first vertical step of the C trace
  right of the frame line), taken to be at the same column in A (the panels share the frame line
  and the time scale);
- voltage origin: the horizontal line drawn in A is not at the starting level of the trace and
  its potential is not given, so voltages are measured from the trace's own level before the
  stimulus (I = 0), the centre of its run halfway between the frame line and the step onset;
- current origin: the I = 0 level of the C trace, read the same way.
"""
from __future__ import annotations

import importlib.util
import os

import numpy as np

from boxgraph import digitize as D


def _load(name):
    s = importlib.util.spec_from_file_location(name, os.path.join(os.path.dirname(os.path.abspath(__file__)), name + ".py"))
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


_cs = _load("_cs")
_m = _load("_marks")


def _runs(v, min_len=1):
    out, start = [], None
    for i, f in enumerate(list(v) + [False]):
        if f and start is None:
            start = i
        elif not f and start is not None:
            if i - start >= min_len:
                out.append((start, i - 1))
            start = None
    return out


def _centre(line, near):
    rs = [r for r in _runs(line) if r[0] - 3 <= near <= r[1] + 3]
    if not rs:
        return None
    a, b = rs[0]
    return (a + b) / 2.0, b - a + 1


def calibrate(image):
    ink = _cs.ink_mask(image)
    H, W = ink.shape
    cl = np.array([D._longest_run(ink[:, c])[0] for c in range(W)])
    fc = int(np.argmax(cl[: W // 4]))
    band = ink[:, max(0, fc - 20):fc + 21].any(axis=1)  # the three segments need not share one column exactly
    segs = sorted(_runs(band, 200), key=lambda s: s[0])
    if len(segs) < 3:
        raise RuntimeError(f"frame line has {len(segs)} long segments, expected 3")
    (a0, a1), _, (c0, c1) = segs[0], segs[1], segs[-1]
    fw = _centre(ink[(a0 + a1) // 2], fc)[1]
    # ---- panel A scale bars: right half, inside A's rows
    A = ink[a0:a1 + 1]
    best = None
    for c in range(W // 2, W):
        for r0, r1 in _runs(A[:, c], 150):
            if best is None or r1 - r0 > best[2] - best[1]:
                best = (c, r0, r1)
    vc, vtop, vbot = best
    hb = None
    for r in range(vbot - 40, min(vbot + 40, A.shape[0])):
        for q0, q1 in _runs(A[r, W // 2:vc + 40], 150):
            if hb is None or q1 - q0 > hb[2] - hb[1]:
                hb = (r, q0 + W // 2, q1 + W // 2)
    hrow, hth = _centre(A[:, (hb[1] + hb[2]) // 2], hb[0])
    vcol, vth = _centre(A[vtop + 30], vc)
    ppmv = (hrow - vtop) / 15.0
    ppms = (vcol - hb[1]) / 250.0
    rel_v = (hth / 2 + 2) / (hrow - vtop)
    rel_t = (vth / 2 + 2) / (vcol - hb[1])
    bars_a = (int(hb[1]) - 30, int(a0 + vtop) - 30, W, int(a0 + hrow) + 200)  # bars and their labels, in crop rows
    # ---- panel C: steps and the 10 nA bar
    C = ink[c0:c1 + 1]
    vert = []
    for c in range(fc + int(fw) + 5, W):
        rs = _runs(C[:, c], 40)
        if rs:
            vert.append((c, max(r1 - r0 + 1 for r0, r1 in rs)))
    groups = []
    for c, n in vert:
        if groups and c - groups[-1][-1][0] <= 2:
            groups[-1].append((c, n))
        else:
            groups.append([(c, n)])
    steps = [g for g in groups if len(g) < 60]  # vertical strokes: the trace's steps, then the bar
    onset = (steps[0][0][0] + steps[0][-1][0]) / 2.0
    # the 10 nA bar: the tallest vertical stroke right of the depolarizing step (the trace's tallest
    # stroke); the label's letters beside the bar are shorter
    height = {id(g): max(n for _, n in g) for g in steps}
    depol = max(steps, key=lambda g: height[id(g)])
    bar_c = max((g for g in steps if g[0][0] > depol[-1][0] + 20), key=lambda g: height[id(g)])
    nb_col = int(round((bar_c[0][0] + bar_c[-1][0]) / 2))
    nb = max(_runs(C[:, nb_col], 40), key=lambda r: r[1] - r[0])
    nbw = len(bar_c)
    ppna = (nb[1] - nb[0] + 1) / 10.0
    rel_i = (nbw + 2) / (nb[1] - nb[0] + 1)
    pre = int(round((fc + onset) / 2))
    a_rest = _short_run(A, pre, W)
    c_rest = _short_run(C, pre, W)
    return {"ink": ink, "H": H, "W": W, "fc": fc, "fw": fw, "A": (a0, a1), "C": (c0, c1), "onset": onset,
            "ppmv": ppmv, "ppms": ppms, "ppna": ppna, "rel_v": rel_v, "rel_t": rel_t, "rel_i": rel_i,
            "bars_a": bars_a, "bar_c": (nb_col - nbw - 10, c0 + nb[0] - 20, W, c0 + nb[1] + 20),
            "a_rest": a0 + a_rest, "c_rest": c0 + c_rest}


def _short_run(P, col, W):
    """The trace's level before the stimulus: the ink run in this column whose rows are not part of
    a line running across the panel (A's horizontal reference line)."""
    rs = [r for r in _runs(P[:, col]) if D._longest_run(P[(r[0] + r[1]) // 2])[0] < 0.5 * W]
    if not rs:
        raise RuntimeError("no trace before the stimulus")
    a, b = rs[0]
    return (a + b) / 2.0


def _axes_cal(cal, panel):
    """A dict in the form _cs.read_traced and _marks.read_marks use, for one panel."""
    r0, r1 = cal[panel]
    ink = cal["ink"].copy()
    ink[:max(0, r0 - 40), :] = False  # a marker at the panel's edge may stand past its frame line
    ink[r1 + 41:, :] = False
    ink[:, : cal["fc"] + int(cal["fw"]) + 6] = False
    if panel == "A":
        b0, q0, b1, q1 = cal["bars_a"]
        ink[q0:q1, b0:b1] = False
        # A's horizontal reference line (with its fainter edge rows), so the trace is not followed onto it
        ref = [r for r in range(r0, r1 + 1) if D._longest_run(ink[r])[0] > 0.6 * cal["W"]]
        for r in ref:
            ink[r - 4:r + 5] = False
        rest, per = cal["a_rest"], cal["ppmv"]
    else:
        b0, q0, b1, q1 = cal["bar_c"]
        ink[q0:q1, b0:b1] = False
        rest, per = cal["c_rest"], cal["ppna"]
    xa = D.Axis("linear", [(cal["onset"], 0.0), (cal["onset"] + 100 * cal["ppms"], 100.0)])
    ya = D.Axis("linear", [(rest, 0.0), (rest - 10 * per, 10.0)])
    return {"ink": ink, "xa": xa, "ya": ya, "xband": (cal["H"] + 10, cal["H"] + 10), "yband": (0, 0),
            "tick_len": 0, "H": cal["H"], "W": cal["W"]}


def _widen(rows, rel_y, note):
    out = []
    for r in rows:
        if r.get("y") is not None:
            extra = abs(r["y"]) * rel_y
            r = dict(r, lo=r["lo"] - extra, hi=r["hi"] + extra)
            r["note"] += note
        out.append(r)
    return out


def _note(cal):
    return (f"; scale bars: {cal['ppms']:.3f} px/msec, {cal['ppmv']:.1f} px/mV, {cal['ppna']:.1f} px/nA "
            f"(scale uncertain by {100 * cal['rel_v']:.1f}% in V, {100 * cal['rel_i']:.1f}% in I, "
            f"{100 * cal['rel_t']:.1f}% in t); t from the step onset in C, V from the level before the stimulus")


def read_voltage(image, at, seeds):
    cal = calibrate(image)
    ac = _axes_cal(cal, "A")
    rows = _cs.read_traced(ac, ac["ink"], at, seed=seeds, max_gap=40)
    return _widen(rows, cal["rel_v"], _note(cal))


def read_current(image, at, seeds):
    cal = calibrate(image)
    cc = _axes_cal(cal, "C")
    rows = _cs.read_traced(cc, cc["ink"], at, seed=seeds, max_gap=40)
    return _widen(rows, cal["rel_i"], _note(cal))


def read_circles(image, picks, **kw):
    cal = calibrate(image)
    ac = _axes_cal(cal, "A")
    rows = _m.read_marks(image, None, "open", picks, cal=ac, **kw)
    return _widen(rows, cal["rel_v"], _note(cal))
