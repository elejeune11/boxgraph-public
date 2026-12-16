"""Fig. 3 (PDF p. 4): the theory curves of panels (a) and (b), drawn in light blue.

Calibration (see _draux.py): (a) x: the seven long ticks on the bottom frame are 10^0 ... 10^6,
the frame sides 10^-1 (left) and 10^7 (right); y: the two long ticks on the left frame are 10^0
and 10^-1 (top to bottom), the bottom frame 10^-2. (b) x: the five long ticks are 10^1 ... 10^5,
the frame sides 10^0 and 10^6; y: the two long ticks are 10^2 and 10^1, the frame top 10^3 and
bottom 10^0. All log10 axes.

Curve: pixels within 45 (RGB distance) of the theory colour, sampled from the legend line
(about rgb(104, 168, 216)); in (a) the dashed black asymptote of Eq. 10 is drawn over the blue
curve for V/Vc above about 10, and the grey dashed line at 10^0 crosses it on the
left, so non-white pixels within 12 px of the blue mask are added to it. The curve
is followed from the left frame rightwards (trace in _draux.py), which keeps it apart from the
legend's sample line; a column where a marker or the dashes make the run much thicker than the
line is not taken, and the value there is interpolated. The interval is the half run length
plus 2 px, twice the axis rms misfit, and the x misfit times the local slope.
"""
import importlib.util
from pathlib import Path

import numpy as np
from scipy import ndimage as ndi


def _shared():
    spec = importlib.util.spec_from_file_location("draux2026_shared", Path(__file__).with_name("_draux.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


BLUE = (104, 168, 216)


def _cal(D, dk, fr, panel):
    top, bottom, left, right = fr
    xm = D.majors(D.ticks(dk, fr, "bottom"), 45)
    ym = D.majors(D.ticks(dk, fr, "left"), 45)
    if panel == "a":
        if len(xm) != 7 or len(ym) != 2:
            raise RuntimeError(f"Fig. 3(a): expected 7 x and 2 y majors, found {xm} {ym}")
        xa = D.Axis([left] + xm + [right], [10.0 ** e for e in range(-1, 8)], True)
        ya = D.Axis(ym + [bottom], [1.0, 0.1, 0.01], True)
    else:
        if len(xm) != 5 or len(ym) != 2:
            raise RuntimeError(f"Fig. 3(b): expected 5 x and 2 y majors, found {xm} {ym}")
        xa = D.Axis([left] + xm + [right], [10.0 ** e for e in range(0, 7)], True)
        ya = D.Axis([top] + ym + [bottom], [1000.0, 100.0, 10.0, 1.0], True)
    return xa, ya


def read_theory(image, at, panel):
    D = _shared()
    dk = D.dark(image)
    fr = D.frame(dk)
    top, bottom, left, right = fr
    xa, ya = _cal(D, dk, fr, panel)
    m = D.colour_mask(image, BLUE, 45)
    if panel == "a":
        near = ndi.binary_dilation(m, iterations=12)
        m = m | (D.dark(image, 200) & near)
    c0 = left + 70
    pts, lw = D.trace(m, c0, right - 8, top + 8, bottom - 8, tol=30, maxgap=150)
    # the part left of the start column (inside the tick band): extend the trace leftwards
    pts2, _ = D.trace(m, c0, left + 4, top + 8, bottom - 8, seed_row=pts[min(pts)][0], tol=30, maxgap=150)
    pts2.update(pts)
    return D.read_traced(pts2, xa, ya, at, extra_note=f"; line {lw:.0f} px thick")
