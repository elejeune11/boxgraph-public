"""Shared reading code for Fig. 1B (PDF p. 2): average pressure gradient (mmHg) against distal APV
(cm/s) at baseline and hyperemia for the four FFR/CFR groups, one marker per group and state:
open square (FFR < 0.75 and CFR < 2.0), filled triangle (group A), filled square (group B), open triangle
(FFR >= 0.75 and CFR >= 2.0). A scanned raster, rendered at 1200 dpi.

Calibration, all from the image (ink is gray < 128):
- the y axis is the leftmost group of columns with ink over 40% of the height; the x axis the lowest
  group of rows with ink over 40% of the width.
- x ticks: columns where ink hangs below the x axis by at least a quarter of the longest such run,
  matched left to right to 0, 5, ..., 40 (labels printed at 0, 10, 20, 30, 40, a tick between each).
  y ticks: rows where ink stands left of the y axis, matched bottom to top to 0, 5, ..., 60 (labels at
  0, 10, ... 60); the 0 tick is on the x axis line. Straight-line fits; the largest misfit in pixels is
  added to every interval.
Markers (inside the axes, below the legend box, whose frame is the largest ink component in the top
right):
- filled markers: blobs of at least 2000 px that survive an opening by a 13 x 13 square (the lines,
  about 12 px thick, do not; short stubs where a line meets a marker are under 2000 px). Square or
  triangle by how much of its bounding box the blob fills (> 0.9: square). The opening blunts a
  triangle's apex by up to 8 px, so 4 px more is added to a triangle's y interval.
- open markers: enclosed holes of the ink (filled holes minus ink) of at least 300 px; pieces of one
  hole cut by a line through the marker are joined (dilation by 15 px). Square or triangle by how much
  of the joined bounding box the hole pixels fill (> 0.6: square).
- the position of a marker is the centre of its bounding box (the plotted point of a symbol). For a
  triangle the centroid lies a sixth of its height lower; that is added to the y interval.
Intervals (95%): +- (3 px + misfit) for squares; for triangles +- (3 px + height/6 + misfit) in y.
"""
import numpy as np
from scipy import ndimage

KINDS = ("open_square", "filled_triangle", "filled_square", "open_triangle")


def _groups(idx):
    out, cur = [], []
    for i in idx:
        if cur and i != cur[-1] + 1:
            out.append(cur)
            cur = []
        cur.append(int(i))
    if cur:
        out.append(cur)
    return out


def _run(line):
    n = 0
    while n < len(line) and line[n]:
        n += 1
    return n


def _fit(pos, labels, what):
    if len(pos) != len(labels):
        raise ValueError(f"{what}: {len(pos)} ticks found for {len(labels)} labels: {pos}")
    p = np.array(pos, float)
    v = np.array(labels, float)
    b, a = np.polyfit(p, v, 1)
    mis = float(np.max(np.abs((v - a) / b - p)))
    return a, b, mis


def calibrate(d):
    H, W = d.shape
    yc = _groups(np.flatnonzero(d.sum(0) > 0.4 * H))[0]
    xr = _groups(np.flatnonzero(d.sum(1) > 0.4 * W))[-1]
    below = np.array([_run(d[xr[-1] + 1:, c]) for c in range(W)])
    below[: yc[0] - 3] = 0
    xt = [float(np.mean(g)) for g in _groups(np.flatnonzero(below >= 0.25 * below.max()))]
    xa, xb, xm = _fit(xt, [5.0 * i for i in range(9)], "x axis")
    left = np.array([_run(d[r, : yc[0]][::-1]) for r in range(H)])
    left[xr[0] - 3:] = 0
    yt = [float(np.mean(g)) for g in _groups(np.flatnonzero(left >= 0.4 * left.max()))]
    yt = [t for t in yt if abs(t - float(np.mean(xr))) > 12]
    yt.append(float(np.mean(xr)))
    yt = sorted(yt, reverse=True)
    ya, yb, ym = _fit(yt, [5.0 * i for i in range(13)], "y axis")
    return dict(yc=yc, xr=xr, xa=xa, xb=xb, xm=xm, ya=ya, yb=yb, ym=ym, nx=len(xt), ny=len(yt))


def find_markers(image):
    g = np.asarray(image, float)[..., :3].mean(axis=2)
    d = g < 128
    H, W = d.shape
    cal = calibrate(d)
    # legend frame: the ink component with the widest bounding box that starts right of the axis
    lab, n = ndimage.label(d)
    best, legend_bottom = 0, 0
    for i, sl in enumerate(ndimage.find_objects(lab), start=1):
        w = sl[1].stop - sl[1].start
        if sl[1].start > cal["yc"][-1] + 50 and w > best:
            best, legend_bottom = w, sl[0].stop
    inner = np.zeros_like(d)
    inner[legend_bottom + 5: cal["xr"][0] - 2, cal["yc"][-1] + 2:] = True
    found = []
    # filled markers
    solid = ndimage.binary_opening(d & inner, structure=np.ones((13, 13)))
    lab, n = ndimage.label(solid)
    for i, sl in enumerate(ndimage.find_objects(lab), start=1):
        sub = lab[sl] == i
        if sub.sum() < 2000:
            continue
        fill = sub.mean()
        hgt = sl[0].stop - sl[0].start
        kind = "filled_square" if fill > 0.9 else "filled_triangle"
        found.append((kind, 0.5 * (sl[1].start + sl[1].stop - 1), 0.5 * (sl[0].start + sl[0].stop - 1), hgt))
    # open markers: holes
    holes = ndimage.binary_fill_holes(d) & ~d & inner
    lab, n = ndimage.label(holes)
    keep = np.zeros_like(holes)
    for i, sl in enumerate(ndimage.find_objects(lab), start=1):
        sub = lab[sl] == i
        if sub.sum() >= 300:
            keep[sl] |= sub
    joined, n = ndimage.label(ndimage.binary_dilation(keep, iterations=15))
    for i, sl in enumerate(ndimage.find_objects(joined), start=1):
        sub = (joined[sl] == i) & keep[sl]
        rr, cc = np.nonzero(sub)
        r0, r1, c0, c1 = rr.min(), rr.max(), cc.min(), cc.max()
        fill = sub[r0:r1 + 1, c0:c1 + 1].mean()
        kind = "open_square" if fill > 0.6 else "open_triangle"
        found.append((kind, sl[1].start + 0.5 * (c0 + c1), sl[0].start + 0.5 * (r0 + r1), r1 - r0 + 1))
    return cal, sorted(found, key=lambda t: (t[0], t[1]))


def read_kind(image, kind, state="both", swap=False):
    """Markers of one kind, by x; state 'base' keeps the one at the lower APV, 'hyp' the higher. With
    swap, x is the gradient and y the APV (for checking the APV positions)."""
    cal, found = find_markers(image)
    pts = [f for f in found if f[0] == kind]
    if state == "base":
        pts = pts[:1]
    elif state == "hyp":
        pts = pts[-1:]
    out = []
    mis = max(cal["xm"], cal["ym"])
    for k, col, row, hgt in pts:
        apv = cal["xa"] + cal["xb"] * col
        grad = cal["ya"] + cal["yb"] * row
        hp_x = 3.0 + mis
        hp_y = 3.0 + mis + (hgt / 6.0 + (4.0 if k == "filled_triangle" else 0.0) if "triangle" in k else 0.0)
        note = (f"{k}, {len(pts)} of this kind; marker height {hgt} px; calibration {cal['nx']} x ticks, "
                f"{cal['ny']} y ticks, misfit {mis:.2f} px")
        if not swap:
            h = hp_y * abs(cal["yb"])
            out.append({"x": float(apv), "y": float(grad), "lo": float(grad - h), "hi": float(grad + h),
                        "px": [float(col), float(row)], "px_lo": float(row + hp_y), "px_hi": float(row - hp_y),
                        "note": note + f"; APV +- {hp_x * abs(cal['xb']):.2f} cm/s"})
        else:
            h = hp_x * abs(cal["xb"])
            out.append({"x": float(grad), "y": float(apv), "lo": float(apv - h), "hi": float(apv + h),
                        "px": [float(col), float(row)],
                        "note": note + f"; x is the gradient (+- {hp_y * abs(cal['yb']):.2f} mmHg), y the APV"})
    return out
