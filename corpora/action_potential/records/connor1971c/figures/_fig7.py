"""Fig. 7 (p. 14): transient part of the currents after post-spike clamps to -29, -34.5 and -38 mV
(continuous curves, top to bottom) on a logarithmic current axis (nA) against time (msec), with
the fits of the two-time-constant description (A, symbols) and of the fourth power of a simple
exponential (B, symbols).

Calibration, from the image (see _cs.py for the tick finding):
- x: ticks below the x axis every 50 msec from 50 to 350 (labels printed at 100, 200, 300, the
  others evenly between). A tick at the left end of the x axis, left of the y axis, is dropped by
  the best fit. The y axis falls at 0 msec on this fit (checked: the time origin is the clamp onset).
- y (log10): the ticks left of the y axis are those of a logarithmic scale, 2 ... 9, 10, 20, 30,
  40 nA, and the x axis is at 1 nA (labels printed at 1, 5 and 10). They are fitted in log10
  units. The tick labelled "50" is NOT used: on the scale set by the 13 ticks from 1 to 40 nA it
  stands at about 60 nA (the ticks above 40 continue at about 50, 60 and 70 nA, and the "50"
  label sits beside the second of them). Readings above 40 nA are extrapolated from that scale.
  The ticks used are found as the lowest twelve tick marks left of the axis (above the x axis's
  own left end), matched in order from the bottom to 2, 3, ..., 9, 10, 20, 30, 40; the x axis
  band's centre is 1 nA.
"""
from __future__ import annotations

import importlib.util
import math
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

XL = [50, 100, 150, 200, 250, 300, 350]
YL = [2, 3, 4, 5, 6, 7, 8, 9, 10, 20, 30, 40]


def calibrate(image):
    cal = _cs.calibrate(image, XL, [math.log10(v) for v in YL[:2]], x_skip_yaxis=True)  # axes bands, x ticks
    ink = cal["ink"]
    r0, r1 = cal["xband"]
    c0, c1 = cal["yband"]
    ylen = {r: _cs._run_from(ink[r, :c0][::-1]) for r in range(0, r0 - 30)}  # not the x axis's own end
    yt = sorted(_cs._groups(sorted(r for r, n in ylen.items() if 12 <= n <= 160), 45), reverse=True)
    if len(yt) < len(YL):
        raise RuntimeError(f"only {len(yt)} y ticks found")
    marks = [((r0 + r1) / 2 + 0.5, 0.0)] + [(p, math.log10(v)) for p, v in zip(yt[:len(YL)], YL)]
    cal["ya"] = D.Axis("linear", marks)
    cal["yt"] = [p for p, _ in marks]
    cal["tick_len"] = int(np.median([n for n in ylen.values() if 12 <= n <= 160]))
    return cal


def read_curve(image, at, seeds):
    cal = calibrate(image)
    rows = _cs.read_traced(cal, _cs.line_mask(cal), at, seed=seeds)
    for r in rows:
        if r.get("y") is not None:
            r["y"], r["lo"], r["hi"] = 10.0 ** r["y"], 10.0 ** r["lo"], 10.0 ** r["hi"]
            r["note"] += "; log10 axis"
    return rows


def read_symbols(image, kind, picks, **kw):
    cal = calibrate(image)
    return _m.read_marks(image, None, kind, picks, cal=cal, ylog=True, **kw)
