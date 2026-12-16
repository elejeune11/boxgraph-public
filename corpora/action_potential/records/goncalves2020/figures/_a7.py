"""Appendix 1-figure 7 (page 39): histograms (step outlines) of the correlation coefficient (CC) between
observation and prediction over the 350 ICG channel models; blue = parameters from the posterior mode,
yellow = parameters from direct curve fitting. One colour per reading, bin by bin.

Calibration (see _ax.py): y from the eight tick marks left of the y spine, matched top to bottom to
350, 300, ..., 0; x from the five tick marks below the x spine matched to 0.900, 0.925, 0.950, 0.975,
1.000.
Bins: the vertical segments of both outlines (columns holding a run of either colour at least 15 px
tall) are the bin edges; the bin width is the smallest spacing between distinct edges, refined by a
least-squares fit of all edges to a regular lattice (edges more than 4 px off it dropped). The
outermost edges are the first and last columns of outline ink (moved inwards by half a line, 7 px);
a bin of near-zero height has no tall vertical segment, so the bins between the leftmost ink and the
first lattice edge are not resolved: that stretch is read as one bin (here 0.900-0.920, whose two
underlying bins both sit at about 0, so its reading stands for both). Each bin is read in its centre column: the value is the centre
of the outline's horizontal run of this colour in that column (the lowest run, since the step outline
draws only the bin's top there; a run with black legend text within 400 px to its right on the same
rows is a legend box and is skipped), +-(half the line thickness + 1 px + misfit). Where the outline of this
colour is absent in the bin's centre column because the other outline is drawn over it (equal heights),
the other colour's line is read and the note says so. A bin top on the zero line reads near 0.
"""
import importlib.util
from pathlib import Path

import numpy as np

_spec = importlib.util.spec_from_file_location("_ax", Path(__file__).with_name("_ax.py"))
A = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(A)

BLUE, YELLOW = (40, 120, 232), (248, 216, 80)


def read_series(image, at, which):
    d = A.dark(image, 40)
    H, W = d.shape
    yc0, yc1, yr0, yr1 = A.y_spine(d, 0, W // 4)
    xr0, xr1, xc0, xc1 = A.x_spine(d, H // 2, H)
    yt = sorted(A.y_ticks(d, yc0, yr0, yr1))
    fy, iy, my = A.fit(yt, [350, 300, 250, 200, 150, 100, 50, 0])
    xt = sorted(c for c, n in A.x_ticks(d, xr1, xc0, xc1))
    fx, ix, mx = A.fit(xt, [0.900, 0.925, 0.950, 0.975, 1.000])
    per = abs(float(fy(0.0)) - float(fy(1.0)))
    mb = A.colour(image, BLUE, 60)
    myl = A.colour(image, YELLOW, 60)
    for m in (mb, myl):
        m[:, : yc1 + 5] = False
        m[xr0 - 2:, :] = False
    # exclude the legend: rows above the topmost bar top are not used for edges
    # the legend boxes (in the top third of the crop) are drawn as vertical segments too: only
    # vertical runs ending below the top third count
    edges = []
    for m in (mb, myl):
        for c in range(yc1 + 5, W):
            rr = A.runs(m[:, c])
            if any(b - a >= 15 and b >= 0.35 * H for a, b in rr):
                edges.append(c)
    # group adjacent columns into edge positions
    keep = [(g[0] + g[-1]) / 2.0 for g in A.groups(sorted(set(edges)))]
    # the outermost edges: the first and last columns of outline ink below the top third (a bin of
    # height near 0 has no tall vertical segment)
    low = (mb | myl)
    low[: int(0.35 * H)] = False
    ink = np.nonzero(low.any(axis=0))[0]
    left, right = float(ink.min()) + 7, float(ink.max()) - 7
    e = np.array(sorted(keep))
    dd = np.diff(e)
    w = float(np.min(dd[dd > 20]))
    for _ in range(2):
        k = np.round((e - e[0]) / w)
        M = np.vstack([np.ones_like(k), k]).T
        e0, w = np.linalg.lstsq(M, e, rcond=None)[0]
        e = e[np.abs(M @ np.array([e0, w]) - e) <= 4]
    lat = [e0 + k * w for k in range(-50, 50) if left + 20 < e0 + k * w < right - 20]
    bounds = [left] + lat + [right]
    own, other = (mb, myl) if which == "blue" else (myl, mb)
    out = []
    for j in range(len(bounds) - 1):
        mid = (bounds[j] + bounds[j + 1]) / 2.0
        cc = int(round(mid))
        x = float(fx(mid))
        def outline_runs(m):
            # a legend box has its black label text beside it on the same rows: not an outline
            return [(a, b) for a, b in A.runs(m[:, cc])
                    if b - a >= 2 and not d[max(a - 20, 0):b + 20, cc:cc + 400].any()]
        rr = outline_runs(own)
        note = ""
        if not rr:
            rr = outline_runs(other)
            note = "this colour's line is under the other colour's line here (equal height): that line read; "
        if not rr:
            out.append({"x": x, "y": None, "note": "no outline in the bin's centre column"})
            continue
        a, b = rr[-1]
        row = (a + b) / 2.0
        y = float(fy(row))
        dy = ((b - a + 1) / 2.0 + 1 + my) * per
        out.append({"x": x, "y": y, "lo": y - dy, "hi": y + dy, "px": [cc, row],
                    "note": note + f"bin {j + 1}, from {float(fx(bounds[j])):.4f} to {float(fx(bounds[j + 1])):.4f}; "
                                   f"y misfit {my:.2f} px, x misfit {mx:.2f} px"})
    return out
