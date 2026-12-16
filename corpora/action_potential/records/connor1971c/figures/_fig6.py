"""Fig. 6 (p. 13): activation of g_K during voltage steps from -40 to -10 mV (upper continuous
trace) and from -40 to -18 mV (lower trace), with the paper's predictions from the two-time-
constant description (squares) and from the fourth power of a simple exponential (circles).

The figure has no axes, only an L-shaped frame (a vertical line at the left, a horizontal line at
the bottom) and scale bars (0.25 umho, 50 msec). Calibration, from the image:
- scales: the vertical bar's length (its top end to the centre of the horizontal bar) is
  0.25 umho; the horizontal bar's length (its left end to the centre of the vertical bar) is
  50 msec. Where along the other bar's thickness a bar ends is not defined, so each scale is
  uncertain by (half that thickness + 2 px) / length, applied to the value read;
- origins, NOT stated in the paper: g_K = 0 is taken at the bottom frame line and t = 0 (the
  step onset) at the left frame line. The symbols stand every 50 msec from about 50 msec on this
  origin, which supports it for time; that the bottom line is g_K = 0 is an assumption (see the
  question q_fig6_origin). Both lines are fitted as straight lines (the scan is slightly
  rotated); the change of the left line's column over the height of the curves is taken as the
  x misfit.
Curves are followed as in _cs.py (frame lines, scale bars and their labels removed) and markers
found as in _marks.py; each value is then measured from the bottom line at its own column.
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


def _centre_of_run(line, near, reach=25):
    idx = np.flatnonzero(line[max(0, near - reach):near + reach + 1])
    if idx.size == 0:
        return None
    idx = idx + max(0, near - reach)
    # the run containing the ink nearest `near`
    k = idx[np.argmin(np.abs(idx - near))]
    a = b = k
    while a - 1 >= 0 and line[a - 1]:
        a -= 1
    while b + 1 < line.size and line[b + 1]:
        b += 1
    return (a + b) / 2.0, b - a + 1


def calibrate(image):
    ink = _cs.ink_mask(image)
    H, W = ink.shape
    rl = np.array([D._longest_run(ink[r]) for r in range(H)])
    cl = np.array([D._longest_run(ink[:, c]) for c in range(W)])
    # frame: the longest horizontal run (bottom line) and the longest vertical run in the left quarter
    rb = int(np.argmax(rl[:, 0]))
    fl = int(np.argmax(cl[: W // 4, 0]))
    c_lo, c_hi = int(rl[rb, 1]), int(rl[rb, 2])
    r_lo, r_hi = int(cl[fl, 1]), int(cl[fl, 2])
    bx, by = [], []
    for c in range(c_lo + 60, c_hi - 60, 10):
        got = _centre_of_run(ink[:, c], rb)
        if got and got[1] < 40:
            bx.append(c)
            by.append(got[0])
    base = np.polyfit(bx, by, 1)  # row of the bottom line at column c
    lx, ly = [], []
    for r in range(r_lo + 60, r_hi - 60, 10):
        got = _centre_of_run(ink[r], fl)
        if got and got[1] < 40:
            ly.append(r)
            lx.append(got[0])
    left = np.polyfit(ly, lx, 1)  # column of the left line at row r
    lw = float(np.median([_centre_of_run(ink[r], fl)[1] for r in ly]))
    bw = float(np.median([_centre_of_run(ink[:, c], rb)[1] for c in bx]))
    # scale bars, right of the middle and above the bottom line
    sub = slice(W // 2, W)
    vc = W // 2 + int(np.argmax(cl[sub, 0] * (cl[sub, 2] < rb - 200)))
    vlen, vtop, vbot = (int(v) for v in cl[vc])
    hr = int(np.argmax([D._longest_run(ink[r, W // 2:])[0] if r < rb - 200 else 0 for r in range(H)]))
    hlen, hl, hrgt = D._longest_run(ink[hr, W // 2:])
    hl, hrgt = hl + W // 2, hrgt + W // 2
    hrow, hth = _centre_of_run(ink[:, (hl + hrgt) // 2], hr)
    vcol, vth = _centre_of_run(ink[vtop + 30], vc)
    ppu_y = (hrow - vtop) / 0.25  # px per umho
    ppu_x = (vcol - hl) / 50.0  # px per msec
    rel_y = (hth / 2 + 2) / (hrow - vtop)
    rel_x = (vth / 2 + 2) / (vcol - hl)
    cal = {"ink": ink, "H": H, "W": W, "base": base, "left": left, "ppu_x": ppu_x, "ppu_y": ppu_y,
           "rel_x": rel_x, "rel_y": rel_y, "bars": (int(hl) - 30, int(vtop) - 30, W, int(hrow) + 260),
           "xband": (int(min(by)) - int(bw), int(max(by)) + int(bw)), "tick_len": 0}
    c_mid = float(np.polyval(left, (r_lo + r_hi) / 2))
    cal["yband"] = (int(c_mid - lw / 2), int(c_mid + lw / 2))
    # straight-line axes for the shared tracing code: x at the left line's mid-height column, y
    # from the bottom line at mid-width (values are recomputed per column below)
    cal["xa"] = D.Axis("linear", [(c_mid, 0.0), (c_mid + 50 * ppu_x, 50.0)])
    cal["xa"].residual_px = abs(left[0]) * (r_hi - r_lo) / 2
    b_mid = float(np.polyval(base, W / 2))
    cal["ya"] = D.Axis("linear", [(b_mid, 0.0), (b_mid - 0.25 * ppu_y, 0.25)])
    cal["ya"].residual_px = 0.0
    return cal


def _remeasure(cal, rows, x_from_px):
    out = []
    for r in rows:
        if r.get("y") is None:
            out.append(r)
            continue
        col, row = r["px"]
        base = float(np.polyval(cal["base"], col))
        y = (base - row) / cal["ppu_y"]
        half = (r["px_hi"] - r["px_lo"]) / 2 / cal["ppu_y"] + abs(y) * cal["rel_y"]
        r = dict(r, y=y, lo=y - half, hi=y + half)
        if x_from_px:
            r["x"] = (col - float(np.polyval(cal["left"], row))) / cal["ppu_x"]
        r["note"] += (f"; scale bars: {cal['ppu_x']:.2f} px/msec, {cal['ppu_y']:.0f} px/umho, scale uncertain by "
                      f"{100 * cal['rel_y']:.1f}% (y), {100 * cal['rel_x']:.1f}% (x); origin at the frame lines (assumed)")
        out.append(r)
    return out


def _mask(cal, kind="line"):
    m = _cs.line_mask(cal) if kind == "line" else cal["ink"].copy()
    c0, r0, c1, r1 = cal["bars"]
    m[r0:r1, c0:c1] = False
    if kind != "line":
        m[cal["xband"][0] - 3:, :] = False
    return m


def read_curve(image, at, seeds):
    cal = calibrate(image)
    rows = _cs.read_traced(cal, _mask(cal), at, seed=seeds)
    return _remeasure(cal, rows, x_from_px=False)


def read_symbols(image, kind, picks, **kw):
    cal = calibrate(image)
    cal2 = dict(cal, ink=_mask(cal, "marks"), xband=(cal["H"], cal["H"]))
    rows = _m.read_marks(image, None, kind, picks, cal=cal2, **kw)
    return sorted(_remeasure(cal, rows, x_from_px=True), key=lambda r: r["x"])
