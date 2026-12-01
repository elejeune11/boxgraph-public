"""Fig. 3 reading code: the horizontal mean-field levels (solid Ns, dashed Nu) drawn across the
stochastic trajectories, for Phi = 1450 (upper pair) and Phi = 450 (lower pair).

Axes from the image: the y axis is the longest vertical dark line; the x axis is the lowest of
the long horizontal dark lines (the solid Ns levels are nearly as long, so the longest one is not
necessarily the axis). Ticks are short strokes on the axes; the long (major) ones are labelled
5, 10, ..., 25 on x (the tick at 0 is the corner) and 50, 100, ..., 350 on y (0 is the corner),
and the corner itself is (0, 0).

The levels are read where no trajectory is drawn: in a band of columns from t = 25.6 to 26.2 s
(right of the last trajectory, left of the labels Ns, Nu). Rows in which at least 30% of the
band is dark ink are line rows; consecutive line rows form one level. There are four, top to
bottom: Ns(1450), Nu(1450), Ns(450), Nu(450). The value is the centre of the level's rows.
"""
import importlib.util
import os

import numpy as np

_spec = importlib.util.spec_from_file_location("novikova2013_axes", os.path.join(os.path.dirname(__file__), "_axes.py"))
A = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(A)

ORDER = ["Ns_1450", "Nu_1450", "Ns_450", "Nu_450"]


def setup(image):
    d = A.dark(image)
    collen = [A._longest_run(d[:, c])[0] for c in range(d.shape[1])]
    cmax = max(collen)
    yc = max(A.groups([c for c in range(d.shape[1]) if collen[c] >= 0.9 * cmax]), key=len)
    rowlen = [A._longest_run(d[r])[0] for r in range(d.shape[0])]
    rmax = max(rowlen)
    xr = A.groups([r for r in range(d.shape[0]) if rowlen[r] >= 0.8 * rmax])[-1]   # the lowest
    _, c0, c1 = A._longest_run(d[xr[len(xr) // 2]])
    _, r0, r1 = A._longest_run(d[:, yc[len(yc) // 2]])
    ax = dict(xrow=(xr[0] - 1, xr[-1]), xext=(c0, c1), ycol=(yc[0] - 1, yc[-1]), yext=(r0, r1))
    corner_c = (ax["ycol"][0] + ax["ycol"][1]) / 2.0 + 0.5
    corner_r = (ax["xrow"][0] + ax["xrow"][1]) / 2.0 + 0.5

    def major(which):
        t = A.ticks(d, ax, which)
        vals, counts = np.unique([L for _, L in t], return_counts=True)
        minor = float(vals[np.argmax(counts)])
        return [p for p, L in t if L >= 1.4 * minor]

    # the level lines start at the y axis and look like ticks there: keep the evenly spaced ones
    xm = sorted(A.regular(major("x")))
    ym = sorted(A.regular(major("y")), reverse=True)
    xax = A.Axis([(corner_c, 0.0)] + [(p, 5.0 * (k + 1)) for k, p in enumerate(xm)])
    yax = A.Axis([(corner_r, 0.0)] + [(p, 50.0 * (k + 1)) for k, p in enumerate(ym)])
    return d, ax, xax, yax


def levels(image):
    d, ax, xax, yax = setup(image)
    c0, c1 = int(round(xax.pixel(25.6))), int(round(xax.pixel(26.2)))
    band = d[: ax["xrow"][0] - 3, c0:c1 + 1]
    frac = band.mean(axis=1)
    rows = [r for r in range(len(frac)) if frac[r] >= 0.3]
    gs = A.groups(rows)
    return gs, xax, yax, (c0, c1), frac


def read_level(image, which):
    gs, xax, yax, (c0, c1), frac = levels(image)
    base = f"x {xax.n} marks misfit {xax.misfit:.2f} px; y {yax.n} marks misfit {yax.misfit:.2f} px"
    if len(gs) != 4:
        return [{"x": 26.0, "y": None, "note": f"{len(gs)} levels found in the band, expected 4; " + base}]
    g = gs[ORDER.index(which)]
    r = (g[0] + g[-1]) / 2.0 + 0.5
    err = max(1.0, 0.5 * len(g)) + max(yax.misfit, 0.5)
    t = float(xax.value((c0 + c1) / 2.0))
    return [{"x": t, "y": float(yax.value(r)), "lo": float(yax.value(r + err)), "hi": float(yax.value(r - err)),
             "px": [(c0 + c1) / 2.0, r], "px_lo": r - err, "px_hi": r + err,
             "note": f"level {which}: rows {g[0]}-{g[-1]}, mean ink {np.mean(frac[g]):.2f} of the band; " + base}]
