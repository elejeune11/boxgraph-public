"""Fig. 2 (PDF p. 3): growth rate sigma-bar against k-bar, one curve per F-bar.

Calibration (see _draux.py): linear axes. x: the frame sides are 0 (left) and 2.5 (right) and
the four long ticks on the bottom frame 0.5, 1, 1.5, 2; y: the frame sides are 4 (top) and -2
(bottom) and the five long ticks on the left frame 3, 2, 1, 0, -1. Bottom-frame ticks are kept
only where they lie within 15 px of the position the frame sides give (curves meeting the
bottom frame make spurious "ticks").

Curves, by legend colour: F-bar = 2 blue, 3 green, 4 yellow, 5 red (pixels within 60 in RGB of
the colour, which leaves out the pale fills). Each curve is solid below sigma-bar = 0 and dashed
above. It is followed from where it enters the frame at the bottom left (the first column,
right of k-bar = 0.25 so clear of the legend, with a run of its colour near the bottom frame)
to the right, bridging dash gaps; the value between dashes is interpolated. The green dotted guide
lines (sigma-bar_0 and k-bar_0) and the green labels are thinner than the curve or away from
it; positions next to them are not read. The interval is the half run length plus 2 px, twice
the axis rms, and the x misfit times the local slope.
"""
import importlib.util
from pathlib import Path


def _shared():
    spec = importlib.util.spec_from_file_location("draux2026_shared", Path(__file__).with_name("_draux.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


COLOURS = {2: (40, 120, 184), 3: (40, 136, 72), 4: (216, 184, 8), 5: (200, 24, 24)}


def _near(found, expect, tol=15):
    out = []
    for e in expect:
        c = [p for p in found if abs(p - e) < tol]
        out.append(c[0] if c else None)
    return out


def read_curve(image, at, F):
    D = _shared()
    dk = D.dark(image)
    fr = D.frame(dk)
    top, bottom, left, right = fr
    xs = [0.5, 1.0, 1.5, 2.0]
    xe = [left + (right - left) * v / 2.5 for v in xs]
    xf = _near([p for p, n in D.ticks(dk, fr, "bottom") if 40 <= n < 60], xe)
    ys = [3.0, 2.0, 1.0, 0.0, -1.0]
    ye = [top + (bottom - top) * (4 - v) / 6.0 for v in ys]
    yf = _near([p for p, n in D.ticks(dk, fr, "left") if 40 <= n < 60], ye)
    xpx = [left] + [p for p in xf if p is not None] + [right]
    xv = [0.0] + [v for v, p in zip(xs, xf) if p is not None] + [2.5]
    ypx = [top] + [p for p in yf if p is not None] + [bottom]
    yv = [4.0] + [v for v, p in zip(ys, yf) if p is not None] + [-2.0]
    if len(xpx) < 5 or len(ypx) < 6:
        raise RuntimeError(f"Fig. 2: too few ticks matched: x {xf}, y {yf}")
    xa = D.Axis(xpx, xv, False)
    ya = D.Axis(ypx, yv, False)
    m = D.colour_mask(image, COLOURS[F], 60)
    c0 = int(round(xa.px(0.25)))
    pts, lw = D.trace(m, c0, right - 6, top + 6, bottom - 6, seed_row=bottom - 20, tol=30, maxgap=160)
    return D.read_traced(pts, xa, ya, at, extra_note=f"; line {lw:.0f} px thick; {len(xpx)} x and {len(ypx)} y marks")
