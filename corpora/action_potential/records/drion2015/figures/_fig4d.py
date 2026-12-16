"""Fig. 4D (page 4, 1200 dpi): the minimum frequency (ordinate) of the coloured points, one per gA, for one
protocol. `protocol` is "up" (steps up: for gA = 150 and 210 the upper of the two points in the same
column) or "down" (steps down: the lower one); for gA = 0, 40, 90 there is one point, shared by both
protocols. The points are taken left to right in the order of their labels (the `at` values).
The abscissa (gs at Vth) is not read: its only printed label is 0, so it cannot be calibrated.

Calibration of y, all from the image (no tick marks are drawn): 0 is the x axis line and 110 the centre of
the label 110; a second reading puts 0 at the centre of the label 0; the interval covers both.
The points: saturated blobs that are round (box 45-100 px, aspect 0.8-1.25, filled > 60%); points whose
centres lie within 40 px of the same column form one gA. A value is the centre of its blob; the interval
adds a quarter of its diameter.
"""
import numpy as np
from scipy import ndimage


def _groups(idx, gap):
    out = []
    for i in idx:
        if out and i - out[-1][-1] <= gap:
            out[-1].append(int(i))
        else:
            out.append([int(i)])
    return out


def read_points(image, at, protocol):
    rgb = image[..., :3].astype(int)
    mx, mn = rgb.max(axis=2), rgb.min(axis=2)
    dark = mx < 90
    rs, cs = dark.sum(axis=1), dark.sum(axis=0)
    x_axis = float(np.mean([r for r in np.nonzero(rs > 0.5 * rs.max())[0] if abs(r - rs.argmax()) < 15]))
    y_axis = float(np.mean([c for c in np.nonzero(cs > 0.5 * cs.max())[0] if abs(c - cs.argmax()) < 15]))
    idx = np.nonzero(dark[:, 0:int(y_axis) - 20].any(axis=1))[0]
    labs = [(g[0] + g[-1]) / 2.0 for g in _groups(idx, 3) if 50 < g[-1] - g[0] < 110]
    lab110 = min(labs)
    lab0 = min(labs, key=lambda r: abs(r - x_axis))
    ya = np.polyfit([x_axis, lab110], [0.0, 110.0], 1)
    yb = np.polyfit([lab0, lab110], [0.0, 110.0], 1)
    sat = (mx - mn) > 60
    lab, n = ndimage.label(sat)
    pts = []
    for i, sl in enumerate(ndimage.find_objects(lab), start=1):
        h, w = sl[0].stop - sl[0].start, sl[1].stop - sl[1].start
        if not (45 <= h <= 100 and 45 <= w <= 100 and 0.8 <= h / w <= 1.25):
            continue
        m = lab[sl] == i
        if m.sum() < 0.6 * h * w:
            continue
        rr, cc = np.nonzero(m)
        pts.append((float(cc.mean() + sl[1].start), float(rr.mean() + sl[0].start), max(h, w)))
    pts.sort()
    cols = []
    for p in pts:
        if cols and abs(p[0] - cols[-1][-1][0]) < 40:
            cols[-1].append(p)
        else:
            cols.append([p])
    if len(cols) != len(at):
        return [{"x": a, "y": None, "note": f"found {len(cols)} columns of points, expected {len(at)}"} for a in at]
    out = []
    for g, col in zip(at, cols):
        c, r, d = (min(col, key=lambda p: p[1]) if protocol == "up" else max(col, key=lambda p: p[1]))
        q = d / 4.0
        vals = [float(np.polyval(f, rr)) for f in (ya, yb) for rr in (r - q, r, r + q)]
        y = float(np.polyval(ya, r) + np.polyval(yb, r)) / 2.0
        out.append({"x": g, "y": y, "lo": min(vals), "hi": max(vals), "px": [c, r],
                    "note": (f"point centre col {c:.0f}, row {r:.0f} ({len(col)} in its column); axis row "
                             f"{x_axis:.0f}, label 0 at {lab0:.0f}, label 110 at {lab110:.0f}")})
    return out
