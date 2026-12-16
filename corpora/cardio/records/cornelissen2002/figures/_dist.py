"""Figs. 6-9 (PDF pp. 6-8): distributions over the compartments, in stacked panels A-D that share one
logarithmic diameter axis (labels 10, 100, 500 under the bottom panel). Markers joined by lines; the
case is told by the marker's shape, the compartment by its fill (white, grey or black).

Calibration, all from the crop (one crop holds all four panels of a figure):
  y axis = the column with most ink in the left part of the crop; its outward ticks are found per panel.
  x axes = long dark rows that start next to the y axis (data lines start further right) and reach
    the right end; one per panel, top to bottom.
  x: the outward ticks under the bottom panel's x axis, 14 of them, matched to 10, 20, ..., 90, 100,
    200, 300, 400, 500 um and fitted in log10.
  y: per panel, its outward ticks between the panel above and its own x axis, matched from the x axis
    (first label) upwards to the panel's printed labels; fitted linearly.
Markers: the ink mask is every non-white pixel (grey fills count), with small enclosed holes (white
marker interiors, at most 1.5 marker areas) filled; markers are found by template matching against
regular shapes (_common.find_markers with the full-size score) sized from the plotted markers
themselves (the median size of the solid blobs that survive an opening with a 21-px square). Where
two shapes claim one place the better match wins. Each reading returns the markers of one shape in one
panel; the interval is the span of rows where the shape fits wholly in ink, plus the calibration misfit.
"""
import importlib.util
from pathlib import Path

import numpy as np

_s = importlib.util.spec_from_file_location("cornelissen2002_common", Path(__file__).with_name("_common.py"))
C = importlib.util.module_from_spec(_s)
_s.loader.exec_module(C)
# a square fits inside these circles with only its corners (about 7% of it) outside: the full-size
# symbol must lie in ink over 97% of its area here
C.FULL_COV = 0.97

GREY = 236  # the lightest grey fills are 200-230 in the rendered scans; paper is above 240
XLAB = [10, 20, 30, 40, 50, 60, 70, 80, 90, 100, 200, 300, 400, 500]
PROP = {"circle": (1.0, 1.0), "square": (0.91, 0.91), "up": (0.91, 0.82), "down": (0.91, 0.82),
        "diamond": (1.0, 1.0)}


def frame(d):
    H, W = d.shape
    cl = d[:, : W // 4].sum(axis=0)
    yc = int(np.argmax(cl))
    run = [c for c in range(max(yc - 12, 0), min(yc + 12, W)) if cl[c] >= 0.8 * cl[yc]]
    ycols = (min(run), max(run))
    # an x axis row: ink over most of the width right of the y axis (white-filled markers sitting on
    # it may break it), starting within 120 px of the y axis (a data line starts further right)
    c0 = ycols[1] + 120
    share = d[:, c0:].mean(axis=1)
    near = d[:, ycols[1] + 1:c0].any(axis=1)
    rows = [r for r in range(H) if share[r] > 0.75 and near[r]]
    groups = []
    for r in rows:
        if groups and r - groups[-1][-1] <= 2:
            groups[-1].append(r)
        else:
            groups.append([r])
    return ycols, [(g[0], g[-1]) for g in groups if len(g) >= 3]


def log_axis(tx, tol=8.0):
    """Match tick candidates to 10, 20, ..., 500 on a log axis. Markers sitting on the axis add
    tick-like runs, so the decade length is searched: the leftmost tick is 10 (the axis starts
    there), and the decade length that puts the most candidates within `tol` px of the predicted
    tick positions wins; those matched ticks are fitted."""
    x0 = tx[0]
    best = (0, None)
    for L in np.arange(500.0, 4000.0, 1.0):
        pred = [x0 + L * np.log10(v / 10.0) for v in XLAB]
        n = sum(1 for p in pred if min(abs(t - p) for t in tx) <= tol)
        if n > best[0]:
            best = (n, L)
    L = best[1]
    pairs = []
    for v in XLAB:
        p = x0 + L * np.log10(v / 10.0)
        t = min(tx, key=lambda t: abs(t - p))
        if abs(t - p) <= tol:
            pairs.append((t, v))
    if len(pairs) < 8:
        raise ValueError(f"x: only {len(pairs)} ticks match a log axis 10-500 among {tx}")
    return C.dg.Axis("log10", pairs)


def calib(d, ylabels_by_panel):
    ycols, axes = frame(d)
    H, W = d.shape
    tx = sorted(C.major(C.ticks_x(d, axes[-1], ycols[1], W, "out", 2, 14, 0.6)))
    xa = log_axis(tx)
    yas = []
    top = 0
    for (r0, r1), labels in zip(axes, ylabels_by_panel):
        ty = C.major(C.ticks_y(d, ycols, top, r1 + 6, "out", 4, 28))
        yas.append(C.axis_seq(sorted(ty, reverse=True), labels, what="y"))
        top = r1 + 40
    return xa, yas, axes, ycols


def solid_mask(g, s):
    """Fill the white interiors of open markers: enclosed holes about as wide as tall, no larger than
    a marker, and filling a good part of their bounding box (loops between crossing data lines are
    elongated or larger and stay open)."""
    holes = C.ndimage.binary_fill_holes(g) & ~g
    lab, n = C.ndimage.label(holes)
    out = g.copy()
    for k, sl in enumerate(C.ndimage.find_objects(lab), start=1):
        h, w = sl[0].stop - sl[0].start, sl[1].stop - sl[1].start
        m = lab[sl] == k
        # (a marker on an axis or line has its interior split in two halves: up to 2.6 wide as tall)
        if max(h, w) <= s and 0.38 < w / h < 2.6 and m.sum() >= 0.35 * h * w and max(h, w) >= 0.3 * s:
            out[sl] |= m
    return out


def read_spec(image, at, ylabels_by_panel, panel, shapes, which):
    d = C.dark(image)
    xa, yas, axes, ycols = calib(d, ylabels_by_panel)
    g = C.dark(image, GREY)
    H, W = d.shape
    # marker size from the plot: solid blobs surviving an opening with a 21-px square
    blobs = C.blobs(g, (ycols[1] + 20, 0, W, axes[-1][0] - 10), open_size=21, min_area=1500, max_area=20000)
    s = float(np.median([max(b["w"], b["h"]) for b in blobs]))
    mask = solid_mask(g, s)
    temps = {}
    for k in shapes:
        fw, fh = PROP[k]
        t = C.synth(k, int(round(fw * s)), int(round(fh * s)))
        temps[k] = C.ndimage.binary_erosion(t, iterations=4)
    top = 0 if panel == 0 else axes[panel - 1][1] + 40
    box = (ycols[1] + 10, top, W, axes[panel][1] + int(0.7 * s))
    found = {k: C.find_markers(mask, t, box, min_score=0.3, grow=4) for k, t in temps.items()}
    found = corners(mask, C.resolve(found), s, shapes)
    return [C.marker_reading(m, xa, yas[panel]) for m in found[which]]


PATTERN = {(2, 2): "square", (0, 2): "up", (2, 0): "down"}


def corners(mask, found, s, shapes):
    """Check each marker by the corners of its box (0.38 s from the centre both ways): ink at all four
    is a square, at the two lower only an upright triangle, at the two upper only an inverted one, at
    none a circle (or a diamond). A marker whose corners say another shape of this figure, with no
    marker of that shape already there, is given to that shape."""
    def ink(r, c):
        r, c = int(round(r)), int(round(c))
        return bool(mask[max(r - 2, 0):r + 3, max(c - 2, 0):c + 3].all())

    roundish = [k for k in shapes if k in ("circle", "diamond")]
    out = {k: [] for k in found}
    found = dict(found)
    for k, ms in found.items():
        for m in ms:
            o = 0.38 * s
            top = ink(m["row"] - o, m["col"] - o) + ink(m["row"] - o, m["col"] + o)
            bot = ink(m["row"] + o, m["col"] - o) + ink(m["row"] + o, m["col"] + o)
            # only the unambiguous moves: a triangle whose four corners are ink is a square, a
            # square whose four corners are paper is round (lines through a marker can ink a
            # corner, so a round marker is never moved by its corners)
            say = None
            if k in ("up", "down") and (top, bot) == (2, 2):
                say = "square"
            elif k == "square" and (top, bot) == (0, 0) and len(roundish) == 1:
                say = roundish[0]
            if say and say in shapes and all(abs(m["col"] - o_["col"]) > 0.5 * s or abs(m["row"] - o_["row"]) > 0.5 * s
                                             for o_ in found.get(say, [])):
                out[say].append(m)
            else:
                out[k].append(m)
    for k in out:
        out[k].sort(key=lambda m: m["col"])
    return out
