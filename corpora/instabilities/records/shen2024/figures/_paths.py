"""Reading code for the FE equilibrium-path panels of shen2024: Fig. 7(b-1)-(b-4), Fig. 7(d) (left)
and Fig. 9(a)-(c). Each panel plots F_top/F_top^cr (y) against g_f (x).

Built on _shen.py (frame, ticks, axis fit, line and marker reading), which is not changed:
  Fig. 7(b), 7(d): no grid; long ticks (19-29 px) are told from short ones (9-16 px) by length and
           matched to the printed labels (`calibrate`); each axis is read on the one frame side
           whose ticks no curve or marker touches;
  Fig. 9:  light grey grid lines at the labelled values (`calibrate_grid`).
Markers: hollow black circles (bifurcation points) and downward triangles (Fig. 7(d), points E1-E5)
by outline matching (`read_markers`), the black 'x' (E6) by a cross template, and the filled
black dots (limit points, Fig. 9) as the blobs left after an opening that removes all strokes
thinner than half a dot.
"""
import importlib.util
import math
import os

import numpy as np
from scipy import ndimage
from scipy.signal import fftconvolve

_spec = importlib.util.spec_from_file_location("shen2024_figs", os.path.join(os.path.dirname(__file__), "_shen.py"))
S = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(S)

# Labels of the long ticks strictly inside each box (in pixel order: left to right for x, top to
# bottom for y) and those printed at a frame line (lo: left / bottom, hi: right / top).
PANELS = {
    # (b-1) mu_f/mu_s = 1.5: x 0.45 at the left frame, long ticks 0.5, 0.55 (right frame unlabelled);
    # y long ticks 1.4 ... 0.6 (frames unlabelled)
    "7b1": dict(x=dict(scale="linear", ticks=[0.5, 0.55], lo=0.45),
                y=dict(scale="linear", ticks=[1.4, 1.2, 1.0, 0.8, 0.6]), sides={"x": "top", "y": "right"}),
    # (b-2) mu_f/mu_s = 2: x long tick 0.435, 0.44 at the right frame; y long ticks 1.4, 1.2, 1,
    # 1.6 at the top frame
    "7b2": dict(x=dict(scale="linear", ticks=[0.435], hi=0.44),
                y=dict(scale="linear", ticks=[1.4, 1.2, 1.0], hi=1.6), sides={"x": "top", "y": "right"}),
    # (b-3) mu_f/mu_s = 10: x 0.1 at the left frame, long ticks 0.2, 0.3; y long ticks 15, 10, 5
    "7b3": dict(x=dict(scale="linear", ticks=[0.2, 0.3], lo=0.1),
                y=dict(scale="linear", ticks=[15, 10, 5]), sides={"x": "top", "y": "left"}),
    # (b-4) mu_f/mu_s = 50: x long ticks 0.1, 0.2, 0.3; y long ticks 30, 20, 10, 0 at the bottom frame
    "7b4": dict(x=dict(scale="linear", ticks=[0.1, 0.2, 0.3]),
                y=dict(scale="linear", ticks=[30, 20, 10], lo=0.0), sides={"x": "top", "y": "right"}),
    # (d) mu_f/mu_s = 1.5: x 0.4 at the left frame, long ticks 0.45, 0.5, 0.55; y long ticks 5 ... 1
    "7d": dict(x=dict(scale="linear", ticks=[0.45, 0.5, 0.55], lo=0.4),
               y=dict(scale="linear", ticks=[5, 4, 3, 2, 1]), sides={"x": "top", "y": "right"}),
}
GRID = {
    "9a": dict(x=dict(grid=[0.155, 0.16, 0.165], hi=0.17), y=dict(grid=[15, 10, 5], lo=0.0, hi=20)),
    "9b": dict(x=dict(grid=[0.155, 0.16, 0.165], hi=0.17), y=dict(grid=[12, 10, 8, 6, 4], lo=2, hi=14)),
    "9c": dict(x=dict(grid=[0.156, 0.158], hi=0.16), y=dict(grid=[3, 2.8, 2.6, 2.4], lo=2.2, hi=3.2)),
}


def load(img, panel):
    if panel in GRID:
        return S.calibrate_grid(img, **GRID[panel])
    return S.calibrate(img, **PANELS[panel])


def line(image, at, panel, kind, note=""):
    """One coloured line ('blue' stable, 'red' unstable) at each g_f of `at`."""
    cal = load(image, panel)
    m = S.interior(cal, S.colour(image, kind))
    return S.read_line(image, cal, at, m, note=f"{kind} path, panel {panel}" + (f"; {note}" if note else ""))


def _hollow_peaks(m, shape, sizes, t, thr, core=0.6, max_core=0.03, max_ring=0.12):
    """Outline matches of `shape` whose inside is empty of black ink: the bowls of the letters
    'B', 'P' and the digits in the labels next to each marker also match an outline, but a
    stroke crosses their middle. For each size, the peaks above thr with an empty core (share of
    black ink within `core` of the half size below `max_core`); the size with the best such
    peak is kept. Returns [(col, row, score)], size."""
    mf = m.astype(float)
    best = None
    for s in sizes:
        T = S._outline(shape, s, t)
        score = fftconvolve(mf, T[::-1, ::-1], mode="same") / T.sum()
        r_in = core * s / 2.0
        n = int(2 * r_in) + 1
        yy, xx = np.mgrid[0:n, 0:n] + 0.5 - n / 2.0
        D = ((xx * xx + yy * yy) <= r_in * r_in).astype(float)
        fill = fftconvolve(mf, D[::-1, ::-1], mode="same") / D.sum()
        if shape == "tri_down":
            # the triangle's inscribed circle lies about s/8 above the centre of its box
            fill = np.roll(fill, int(round(s / 8.0)), axis=0)
        ok = (score >= thr) & (fill <= max_core)
        if shape == "circle":
            # a bowl of a serif letter has its stem or its other bowl just outside it: the ring
            # from 1.2 to 1.45 half sizes must be nearly clear of black ink (a crossing line or
            # leader line covers far less than a stem)
            q = int(1.45 * s / 2) + 1
            yy2, xx2 = np.mgrid[-q:q + 1, -q:q + 1]
            rr = np.hypot(yy2, xx2)
            R = ((rr >= 1.2 * s / 2) & (rr <= 1.45 * s / 2)).astype(float)
            ring = fftconvolve(mf, R[::-1, ::-1], mode="same") / R.sum()
            ok &= ring <= max_ring

        pk = ok & (score == ndimage.maximum_filter(score, size=max(3, int(0.5 * s))))
        lab, k = ndimage.label(pk)
        cents = ndimage.center_of_mass(pk, lab, range(1, k + 1))
        cand = sorted(((float(score[int(r), int(c)]), c + 0.5, r + 0.5) for r, c in cents), reverse=True)
        top = cand[0][0] if cand else 0.0
        if best is None or top > best[0]:
            best = (top, s, cand)
    _, s, cand = best
    out = []
    for sc, c, r in cand:
        if all(math.hypot(c - q[0], r - q[1]) > 0.4 * s for q in out):
            out.append((c, r, sc))
    return out, s


def _points(cal, pts, s, t, shape, note):
    X, Y = cal["x"], cal["y"]
    out = []
    for c, r, sc in sorted(pts):
        err = 1.5 + t / 2.0 + max(Y.misfit, 0.5)
        ex = abs(X.value(c + 1.5 + t / 2 + max(X.misfit, 0.5)) - X.value(c))
        up = s / 6.0 if shape == "tri_down" else 0.0  # box centre or centroid: both covered
        lo, hi = Y.value(r + err), Y.value(r - err - up)
        out.append({"x": X.value(c), "y": Y.value(r), "lo": min(lo, hi), "hi": max(lo, hi), "px": [c, r],
                    "px_lo": r - err - up, "px_hi": r + err,
                    "note": f"{shape} of {s} px, outline match {sc:.2f}, empty inside, centre of its box"
                    + (" (interval reaches its centroid)" if up else "")
                    + f"; x +-{ex:.3g}; " + S.describe(cal) + f"; {note}"})
    return out


def circles(image, panel, sizes, t, thr=0.6, max_ring=0.12):
    """Hollow black circles (bifurcation points), each at the centre of its outline. max_ring is
    raised where two circles overlap (the other circle then lies in the ring)."""
    cal = load(image, panel)
    m = S.interior(cal, S.neutral(image), margin=-30)
    pts, s = _hollow_peaks(m, "circle", sizes, t, thr, max_ring=max_ring)
    return _points(cal, pts, s, t, "circle", f"bifurcation point, panel {panel}")


def triangles(image, panel, sizes, t, thr=0.6):
    cal = load(image, panel)
    m = S.interior(cal, S.neutral(image), margin=-30)
    pts, s = _hollow_peaks(m, "tri_down", sizes, t, thr, core=0.3)
    return _points(cal, pts, s, t, "tri_down", f"marked state E, panel {panel}")


def _cross(s, t):
    n = int(round(s)) + 2 * int(t) + 4
    yy, xx = np.mgrid[0:n, 0:n] + 0.5
    c = n / 2.0
    d1 = np.abs((xx - c) - (yy - c)) / math.sqrt(2)
    d2 = np.abs((xx - c) + (yy - c)) / math.sqrt(2)
    inside = (np.abs(xx - c) <= s / 2) & (np.abs(yy - c) <= s / 2)
    return (inside & ((d1 <= t / 2) | (d2 <= t / 2))).astype(float)


def crosses(image, panel, sizes, t, thr=0.8):
    """Black 'x' markers: the best cross template; peaks above thr (share of the cross covered)."""
    cal = load(image, panel)
    X, Y = cal["x"], cal["y"]
    m = S.interior(cal, S.neutral(image)).astype(float)
    best = None
    for s in sizes:
        T = _cross(s, t)
        score = fftconvolve(m, T[::-1, ::-1], mode="same") / T.sum()
        k = np.unravel_index(int(np.argmax(score)), score.shape)
        if best is None or score[k] > best[0]:
            best = (float(score[k]), s, k)
    sc, s, (r, c) = best
    if sc < thr:
        return []
    c, r = c + 0.5, r + 0.5
    err = 1.5 + t / 2 + max(Y.misfit, 0.5)
    ex = abs(X.value(c + 1.5 + t / 2 + max(X.misfit, 0.5)) - X.value(c))
    lo, hi = Y.value(r + err), Y.value(r - err)
    return [{"x": X.value(c), "y": Y.value(r), "lo": min(lo, hi), "hi": max(lo, hi), "px": [c, r],
             "px_lo": r - err, "px_hi": r + err,
             "note": f"x marker of {s} px, cross match {sc:.2f}; x +-{ex:.3g}; " + S.describe(cal)}]


def dots(image, panel, radius):
    """Filled black dots (limit points): blobs of black ink that survive an opening by a disk of
    `radius` px (text, frame, ticks and outline markers are thinner), read at their centroid."""
    cal = load(image, panel)
    X, Y = cal["x"], cal["y"]
    m = S.interior(cal, S.neutral(image), margin=-30)
    yy, xx = np.mgrid[-radius:radius + 1, -radius:radius + 1]
    disk = (xx * xx + yy * yy) <= radius * radius
    op = ndimage.binary_opening(m, structure=disk)
    lab, n = ndimage.label(op)
    out = []
    for i in range(1, n + 1):
        rr, cc = np.nonzero(lab == i)
        if len(rr) < 2.0 * disk.sum():  # a dot is at least twice the opening disk
            continue
        r, c = rr.mean() + 0.5, cc.mean() + 0.5
        diam = 2 * math.sqrt(len(rr) / math.pi)
        err = 2.0 + max(Y.misfit, 0.5)
        ex = abs(X.value(c + 2.0 + max(X.misfit, 0.5)) - X.value(c))
        lo, hi = Y.value(r + err), Y.value(r - err)
        out.append({"x": X.value(c), "y": Y.value(r), "lo": min(lo, hi), "hi": max(lo, hi), "px": [c, r],
                    "px_lo": r - err, "px_hi": r + err,
                    "note": f"filled dot (limit point) of {diam:.0f} px, centroid; x +-{ex:.3g}; " + S.describe(cal)})
    return sorted(out, key=lambda p: p["x"])
