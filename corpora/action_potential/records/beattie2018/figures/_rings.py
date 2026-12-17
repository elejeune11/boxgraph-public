"""Shared reading code for the MATLAB-style summary plots of Appendix E (Figs. E8-E10): a thin
closed frame with inward ticks on all four sides, curves with round markers (hollow rings, or
filled discs for the bold "New Model" line). Everything is taken from the rendered crop.

Calibration: the frame is the rows/columns of dark unsaturated ink spanning over half the crop; a
tick is a short dark run from the inner side of the bottom (left) frame line with a partner of
similar length on the top (right) line (the code of _cellgrid.py). The ticks are matched to the
printed labels given by the caller; frame edges carry the first and last label when the caller
says so; each axis is a least-squares line and its worst misfit enters every interval.

The curve is picked by its colour class (see _masks; each is the only curve of that colour in the
plot). A marker is found by circle matching: around the requested column (+-4 px) and for radii
from 1.6 line half-widths + 3 px to 80 px, the score of a centre is the fraction of 64 points on the circle that fall on the
colour. The radius used is the one with the best score over all requested positions (the markers of
one curve have one size); at each x the centre is the mean row of the best-scoring centres (within
2% of the best). A position whose best score is under 0.6 (the marker hidden under other curves) is
reported as not read. Interval: a quarter of the radius (the ring's own thickness), plus the y
calibration misfit, plus one pixel; a marker whose best score is under 0.85 (partly hidden) gets
half the radius instead.
"""
import importlib.util
from pathlib import Path

import numpy as np

_spec = importlib.util.spec_from_file_location("_cellgrid", Path(__file__).with_name("_cellgrid.py"))
_g = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_g)


def _masks(image):
    a = image.astype(int)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    return {
        "red": (r > 190) & (g < 90) & (b < 90),                                         # Experiment (red)
        "blue": (r < 70) & (g > 80) & (g < 150) & (b > 150) & (b - g > 45),            # New Model (0, 114, 189)
        "green": (g > 190) & (r < 90) & (b < 90),                                       # pure green (Mazhari 01)
        "orange": (r > 190) & (g > 80) & (g < 160) & (b < 60),                           # Zeng (E8)
        "black": (r < 60) & (g < 60) & (b < 60),
    }


def _scores(mask, col, R, rows):
    th = np.linspace(0, 2 * np.pi, 64, endpoint=False)
    dc, dr = np.round(R * np.cos(th)).astype(int), np.round(R * np.sin(th)).astype(int)
    h, w = mask.shape
    best = None
    for c in range(int(round(col)) - 4, int(round(col)) + 5):
        cc = np.clip(c + dc, 0, w - 1)
        rr = np.clip(rows[:, None] + dr[None, :], 0, h - 1)
        s = mask[rr, cc[None, :]].mean(axis=1)
        k = int(np.argmax(s))
        if best is None or s[k] > best[0]:
            best = (float(s[k]), c, s)
    return best


def _ticks(black, fr, axis):
    """As _cellgrid._ticks, but a tick seen on one side only (its partner covered by a marker) is
    kept when its length is within 25% of the median length of the ticks seen on both sides."""
    th = max(fr["bot"][1] - fr["bot"][0], fr["left"][1] - fr["left"][0]) + 1
    if axis == "x":
        lim = int(0.15 * (fr["bot"][0] - fr["top"][1]))
        span = range(fr["left"][1] + 3, fr["right"][0] - 2)
        a = {c: _g._run_len(black, fr["bot"][0] - 1, c, -1, 0, lim) for c in span}
        b = {c: _g._run_len(black, fr["top"][1] + 1, c, 1, 0, lim) for c in span}
    else:
        lim = int(0.15 * (fr["right"][0] - fr["left"][1]))
        span = range(fr["top"][1] + 3, fr["bot"][0] - 2)
        a = {r: _g._run_len(black, r, fr["left"][1] + 1, 0, 1, lim) for r in span}
        b = {r: _g._run_len(black, r, fr["right"][0] - 1, 0, -1, lim) for r in span}
    groups = []
    for side in (a, b):
        pos = [p for p in span if 6 <= side[p] < lim]
        for grp in _g._groups(sorted(pos)):
            if len(grp) <= 3 * th + 2:
                groups.append(((grp[0] + grp[-1]) / 2.0, max(side[p] for p in grp)))
    groups.sort()
    merged = []   # (position, lengths seen)
    for p, n in groups:
        if merged and abs(p - merged[-1][0]) <= 3 * th:
            merged[-1][1].append(n)
        else:
            merged.append([p, [n]])
    both = [m for m in merged if len(m[1]) >= 2 and abs(m[1][0] - m[1][1]) <= 0.3 * max(m[1])]
    # the typical tick length: from the ticks seen on both sides, else from all (every tick of an
    # axis has one partner covered by markers in some plots)
    med = float(np.median([max(m[1]) for m in (both or merged)])) if merged else 0.0
    return [m[0] for m in merged if (m in both) or (len(m[1]) == 1 and abs(m[1][0] - med) <= 0.25 * med)]


def calibrate(image, x_labels, y_labels, x_edges=True, y_edges=True, x_scale="linear", y_scale="linear"):
    black = _g._black(image)
    fr = _g.frame(black)
    xpos = sorted(_ticks(black, fr, "x"))
    ypos = sorted(_ticks(black, fr, "y"), reverse=True)
    if x_edges:
        xpos = [sum(fr["left"]) / 2.0] + xpos + [sum(fr["right"]) / 2.0]
    if y_edges:
        ypos = [sum(fr["bot"]) / 2.0] + ypos + [sum(fr["top"]) / 2.0]
    if len(xpos) != len(x_labels) or len(ypos) != len(y_labels):
        raise ValueError(f"marks found x {len(xpos)} {xpos} vs {len(x_labels)} labels; "
                         f"y {len(ypos)} {ypos} vs {len(y_labels)} labels")
    return _g.Axis(x_scale, list(zip(xpos, x_labels))), _g.Axis(y_scale, list(zip(ypos, y_labels))), fr, black


def read_rings(image, at, x_labels, y_labels, cls, x_edges=True, y_edges=True, y_scale="linear", x_scale="linear"):
    xa, ya, fr, black = calibrate(image, x_labels, y_labels, x_edges, y_edges, x_scale=x_scale, y_scale=y_scale)
    mask = _masks(image)[cls]
    mis_y = max(ya.residual_px, 0.5)
    rows = np.arange(fr["top"][0] - 40, fr["bot"][1] + 41)
    rows = rows[(rows >= 0) & (rows < image.shape[0])]
    cols = [xa.to_pixel(x) for x in at]
    # a circle narrower than the line itself lies wholly on the line: start above the line's width
    # (h, the commonest ridge of the colour's distance transform, as in _cellgrid._markers)
    from scipy import ndimage
    dt = ndimage.distance_transform_edt(mask)
    ridge = np.round(dt[(dt == ndimage.maximum_filter(dt, size=3)) & (dt >= 2)]).astype(int)
    h = float(np.argmax(np.bincount(ridge))) if ridge.size else 2.0
    radii = list(range(int(1.6 * h) + 3, 81, 2))
    tot = [sum(_scores(mask, c, R, rows)[0] for c in cols) for R in radii]
    R = radii[int(np.argmax(tot))]
    out = []
    for x, col in zip(at, cols):
        sc, c, s = _scores(mask, col, R, rows)
        note = f"x misfit {max(xa.residual_px, 0.5):.1f} px, y misfit {mis_y:.1f} px; marker radius {R} px; circle score {sc:.2f}"
        if sc < 0.6:
            out.append({"x": x, "y": None, "note": note + "; marker hidden under other curves: not read"})
            continue
        good = rows[s >= 0.98 * sc]
        row = float(good.mean())
        spread = float(good.max() - good.min()) / 2.0
        half = (0.25 * R if sc >= 0.85 else 0.5 * R) + spread + mis_y + 1.0
        if sc < 0.85:
            note += "; marker partly hidden: wider interval"
        y = ya.to_value(row)
        v1, v2 = ya.to_value(row - half), ya.to_value(row + half)
        out.append({"x": x, "y": float(y), "lo": float(min(v1, v2)), "hi": float(max(v1, v2)),
                    "px": [float(c), row], "px_lo": row + half, "px_hi": row - half, "note": note})
    return out
