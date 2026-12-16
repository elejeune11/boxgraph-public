"""Shared code for the MATLAB histograms of Figs. 1(c) and 4(b) (PDF pp. 3, 6): two series drawn as
semi-transparent bars over each other with black outlines (the first series light blue, the
second light orange; where both cover a pixel it is brown), and above them one marker per series
with a horizontal error bar (its mean and SD, vivid colours).

Calibration: see _rota.calibrate_box (frame lines and inward ticks matched to the printed labels).

Bars. Bin edges are the dark vertical outlines 12 px above the x axis; the bin width is their
median spacing, and bins are laid from the first to the last edge. In each bin the middle columns
(+/- 6 px) are classed row by row (majority): dark (outline, grey under 100), blue face, orange
face, brown face (both), or paper. Going up from the x axis while the pixels are bar (any face or
outline, gaps up to 4 px), the top of the stack is the centre of its topmost dark run: the taller
series' value. The face just below it says which series is taller (blue: the first, orange: the
second, brown: both equal). The other series' top is the centre of the next dark run below at which
the face turns brown; if the single-colour face reaches the axis, the other series is 0 there.
Interval: half the outline's thickness + 2 px + the calibration misfit.

Markers: a vivid colour mask; the error bar is the row with the most of it, its ends the extent of
that row's run (the caps); the marker is the columns, at least 20 px from the caps, where the mask
is more than 2.5 times the bar's thickness tall; its centre column is the value.
"""
import importlib.util
from pathlib import Path

import numpy as np

_spec = importlib.util.spec_from_file_location("rota_fig", Path(__file__).with_name("_rota.py"))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)

PAPER, DARK, BLUE, ORANGE, BROWN = 0, 1, 2, 3, 4


def calibrate_grid(image, x_labels, y_labels):
    """For a plot whose ticks are hidden but which has solid grid lines (Fig. 1c): the lines of
    non-paper pixels (grey under 248: the grid is faint) spanning over 80% of the crop are the frame and the grid lines.
    x: the left frame line, the vertical grid lines, the right frame line, matched in order to the
    labels (first and last at the frame lines). y: the bottom frame line and the horizontal grid
    lines from the bottom up, matched to the labels from the lowest; the top frame is unlabelled."""
    g = F.gray(image)
    ink = g < 248
    rows = [(a + b - 1) / 2.0 for a, b in F.lines(ink, 0, 0.8)]
    cols = [(a + b - 1) / 2.0 for a, b in F.lines(ink, 1, 0.8)]
    x = F.Axis(cols, x_labels, "linear", "x") if len(cols) == len(x_labels) else None
    if x is None:
        raise RuntimeError(f"x: {len(cols)} vertical lines for {len(x_labels)} labels: {cols}")
    ys = sorted(rows, reverse=True)[:len(y_labels)]
    y = F.Axis(ys, y_labels, "linear", "y")
    frame = F.gray(image) < 190
    return dict(x=x, y=y, box=(cols[0], min(rows), cols[-1], max(rows)), ink=frame)


def classify(image):
    im = image[..., :3].astype(int)
    r, g, b = im[..., 0], im[..., 1], im[..., 2]
    gr = im.mean(axis=2)
    c = np.full(r.shape, PAPER)
    c[(b - r > 40) & (gr < 235)] = BLUE
    c[(r - b > 80) & (g > 130)] = ORANGE
    c[(r - b > 30) & (g <= 130) & (gr >= 100)] = BROWN
    c[gr < 100] = DARK
    return c


def _runs_of(col, k):
    return [(s, e) for s, e in F.runs(col == k)]


def bars(image, cal):
    """Readings for both series: (first, second), each a list of {x, y, ...} by bin centre."""
    x, y = cal["x"], cal["y"]
    c0, r0, c1, r1 = cal["box"]
    cls = classify(image)
    axis = int(round(r1))
    # edges: dark vertical runs on rows 12 to 25 px above the axis (above the bars' bottom outline,
    # low enough to cross short bars), merged across rows
    cand = sorted((s + e - 1) / 2.0 for d in range(12, 26, 3)
                  for s, e in F.runs(cls[axis - d] == DARK) if 12 <= e - s < 40 and s > c0 + 3 and e < c1 - 3)
    # (bar outlines are 15-20 px wide here; the axis ticks pointing up are under 10 px)
    edges = []
    for p in cand:
        if edges and p - edges[-1][-1] < 15:
            edges[-1].append(p)
        else:
            edges.append([p])
    edges = [float(np.mean(g)) for g in edges if len(g) >= 2]
    w = float(np.median(np.diff(edges)))
    # every gap between neighbouring edges near a whole number of bin widths is that many bins; one
    # more bin at either end where there is bar (not paper) just above the axis there
    centres = []
    for a, b in zip(edges, edges[1:]):
        n = int(round((b - a) / w))
        if n >= 1 and abs((b - a) - n * w) < 0.3 * w:
            centres += [a + (i + 0.5) * (b - a) / n for i in range(n)]
    for side, e in ((-1, edges[0]), (1, edges[-1])):
        cc = e + side * w / 2
        if c0 < cc < c1 and np.any(cls[axis - 30:axis - 20, int(cc) - 3:int(cc) + 4] != PAPER):
            centres.append(cc)
    centres = sorted(centres)
    out_a, out_b = [], []
    mis = max(x.mis, y.mis)
    for cc in centres:
        cols = cls[:, int(cc) - 6:int(cc) + 7]
        col = np.array([np.bincount(row, minlength=5).argmax() for row in cols])
        # walk up from just above the axis line
        j = axis - 1
        while j > 0 and col[j] == DARK:
            j -= 1
        jd = j  # the top of the dark stack on the axis: a bar lower than this hides in the outline
        gap, top = 0, j
        while j > int(r0) and gap <= 4:
            if col[j] == PAPER:
                gap += 1
            else:
                gap, top = 0, j
            j -= 1
        seg = col[top:axis]
        darks = [(s + top, e + top) for s, e in _runs_of(seg, DARK) if e - s >= 3]
        # the axis line's own run (touching the axis) is not a bar top
        darks = [d for d in darks if d[1] < axis - 2]
        xv = x.value(cc)
        if not darks:
            # no bar face above the axis outline: any bar here is within the outline's
            # thickness, which cannot tell the series apart; the bin is left out
            continue
        t0, t1 = darks[0]
        below = seg[t1 - top:t1 - top + 15]
        faces = [v for v in below if v in (BLUE, ORANGE, BROWN)]
        face = np.bincount(faces, minlength=5).argmax() if faces else BROWN
        half = (t1 - t0) / 2.0 + 2.0 + mis

        def rd(r, note):
            return {"x": xv, "y": y.value(r), "lo": y.value(r + half), "hi": y.value(r - half), "px": [cc, r],
                    "px_lo": r - half, "px_hi": r + half, "note": note}

        upper = (t0 + t1 - 1) / 2.0
        if face == BROWN:
            a = b = rd(upper, "both series end at the same outline")
        else:
            # the other series: the dark run below which the face turns brown
            low = None
            for s, e in darks[1:]:
                nxt = seg[e - top:e - top + 15]
                if np.sum(nxt == BROWN) > 5:
                    low = (s + e - 1) / 2.0
                    hl = (e - s) / 2.0 + 2.0 + mis
                    break
            if low is None:
                lowr = {"x": xv, "y": 0.0, "lo": 0.0, "hi": y.value(axis - half) - y.value(axis), "px": [cc, axis],
                        "note": "the other series' face reaches the axis: this series is 0 (or hidden in the outline)"}
            else:
                lowr = {"x": xv, "y": y.value(low), "lo": y.value(low + hl), "hi": y.value(low - hl), "px": [cc, low],
                        "px_lo": low - hl, "px_hi": low + hl, "note": "lower of the two: its outline seen through the other face"}
            upr = rd(upper, "taller of the two")
            a, b = (upr, lowr) if face == BLUE else (lowr, upr)
        out_a.append(a)
        out_b.append(b)
    return out_a, out_b


def vivid(image, series):
    im = image[..., :3].astype(int)
    r, g, b = im[..., 0], im[..., 1], im[..., 2]
    if series == "blue":
        return (r < 60) & (b > 150) & (b - r > 120)
    if series == "blue_thin":  # a thin blue line blurred lighter (Fig. 2): any clearly blue pixel
        return (b - r > 70) & (b > 120)
    if series == "orange":  # the thin bar line comes out darker (about (160, 83, 53)) than the marker
        return (r > 140) & (r - b > 80) & (r - g > 50) & (g < 130)
    return (g - r > 30) & (g - b > 60) & (g > 110) & (r < 160)  # green


def marker(image, cal, series, index, band=None, part="centre"):
    """The mean marker of one series with its horizontal error bar. x = the series' position in the
    legend (index); y = the marker's centre (part "centre"), or one end of its error bar ("bar_lo",
    "bar_hi"; nothing for a marker without a bar). The bar ends are separate readings so that the
    mean is judged on the marker's position, not on the spread the bar shows."""
    x = cal["x"]
    m = F.inside(vivid(image, series), cal["box"])
    if band == "above_bars":
        # only the rows above the tallest bar (its faces share the markers' hues)
        a, b = bars(image, cal)
        top = min(min(d["px"][1] for d in a), min(d["px"][1] for d in b))
        band = (0, int(top) - 25)
    if band is not None:
        m[:band[0]] = False
        m[band[1]:] = False
    counts = m.sum(axis=1)
    row = int(np.argmax(counts))
    # the bar's row (+/- 3 px), its runs joined across gaps under 40 px (the marker, blur)
    seg = F.runs(m[max(row - 3, 0):row + 4].any(axis=0))
    merged = [list(seg[0])]
    for a, b in seg[1:]:
        if a - merged[-1][1] < 40:
            merged[-1][1] = b
        else:
            merged.append([a, b])
    s, e = max(merged, key=lambda t: t[1] - t[0])
    # bar thickness: rows around `row` with most of the run
    tall = np.array([m[max(row - 60, 0):row + 60, j].sum() for j in range(m.shape[1])])
    thick = float(np.median(tall[s:e]))  # the bar line's thickness: most columns are bar only
    cand = [j for j in range(s + 20, e - 20) if tall[j] > 2.5 * max(thick, 3)]
    mis = x.mis
    has_bar = e - s > 80
    if not cand:  # no error bar: the marker is the whole run
        cand = list(range(s, e))
        has_bar = False
    cm = float(np.mean(cand))
    err = 2.0 + mis + 0.5 * (max(cand) - min(cand)) * 0.1
    d = {"x": float(index), "y": x.value(cm), "lo": x.value(cm - err), "hi": x.value(cm + err), "px": [cm, row],
         "note": f"marker centre at column {cm:.1f}, row {row}"}
    if part != "centre":
        # an end of the horizontal error bar (the cap's outer edge, less half the cap's width)
        if not has_bar:
            return []
        c = s + 0.5 if part == "bar_lo" else e - 0.5
        o = 3.0 + mis
        return [{"x": float(index), "y": x.value(c), "lo": x.value(c - o), "hi": x.value(c + o), "px": [c, row],
                 "note": f"{part} of the error bar at column {c:.1f}"}]
    if has_bar:
        d["note"] += f"; error bar from column {s} to {e - 1} (read separately)"
    return [d]
