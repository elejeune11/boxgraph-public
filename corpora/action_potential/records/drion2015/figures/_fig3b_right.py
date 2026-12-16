"""Fig. 3B, Right (page 3, 1200 dpi): the coloured points (minimum firing frequency against gs(Vth)), one
per gA (Top) or gCa (Bottom) value, as labelled. Shared code for two features of each point:
- "gs": its abscissa, gs(Vth) in mS/cm2;
- "fmin": its ordinate, the minimum firing frequency in Hz.
The points are taken left to right; the `at` values are the labels of the points in that order (they
increase left to right in both panels). The small black dots between the points are not read.

Calibration, all from the image (no tick marks are drawn):
- x: the y axis line is -3 (label -3 under it), the grey dashed vertical line is 0 (label 0 under it) and
  the centre of the label 5 is 5; a straight line is fitted through the three, and its largest misfit is
  added to the interval. A second fit through the three label centres (-3, 0, 5) is also made and the
  interval covers both;
- y: 0 is the x axis line (label 0 beside it) and 150 the centre of the label 150; a second reading puts 0
  at the centre of the label 0; the interval covers both.
The points: saturated (coloured) blobs that are round (box 45-100 px, aspect 0.8-1.25, filled > 60%);
the number labels are not round and filled. A point's value is the centre of its blob; the interval adds
a quarter of its diameter.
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


def calibrate(image):
    rgb = image[..., :3].astype(int)
    H, W = rgb.shape[:2]
    mx, mn = rgb.max(axis=2), rgb.min(axis=2)
    dark = mx < 90
    rs, cs = dark.sum(axis=1), dark.sum(axis=0)
    x_axis = float(np.mean([r for r in np.nonzero(rs > 0.5 * rs.max())[0] if abs(r - rs.argmax()) < 15]))
    y_axis = float(np.mean([c for c in np.nonzero(cs > 0.5 * cs.max())[0] if abs(c - cs.argmax()) < 15]))
    grey = (mx - mn < 12) & (mx > 40) & (mx < 130)
    gc = grey[:int(x_axis) - 10, int(y_axis) + 30:].sum(axis=0)
    zc = np.nonzero(gc > 0.5 * gc.max())[0] + int(y_axis) + 30
    zero_col = float(np.mean(zc[np.abs(zc - zc[np.argmax(gc[zc - int(y_axis) - 30])]) < 12]))
    # x labels below the axis
    cols = np.nonzero(dark[int(x_axis) + 30:min(H, int(x_axis) + 120), :].any(axis=0))[0]
    xl = [(g[0] + g[-1]) / 2.0 for g in _groups(cols, 25) if g[-1] - g[0] > 15]
    lab_m3 = xl[0]
    lab_0 = min(xl, key=lambda c: abs(c - zero_col))
    lab_5 = xl[-1]
    fa = np.polyfit([y_axis, zero_col, lab_5], [-3.0, 0.0, 5.0], 1)
    fb = np.polyfit([lab_m3, lab_0, lab_5], [-3.0, 0.0, 5.0], 1)
    mis = max(float(np.max(np.abs(np.polyval(f, p) - [-3.0, 0.0, 5.0]))) for f, p in
              ((fa, [y_axis, zero_col, lab_5]), (fb, [lab_m3, lab_0, lab_5])))
    # y labels left of the y axis: glyph runs taller than 50 px
    idx = np.nonzero(dark[:, 0:int(y_axis) - 20].any(axis=1))[0]
    yl = [(g[0] + g[-1]) / 2.0 for g in _groups(idx, 3) if g[-1] - g[0] > 50]
    lab150 = min(yl)
    lab0 = min(yl, key=lambda r: abs(r - x_axis))
    ya = np.polyfit([x_axis, lab150], [0.0, 150.0], 1)
    yb = np.polyfit([lab0, lab150], [0.0, 150.0], 1)
    return {"fa": fa, "fb": fb, "xmis": mis, "ya": ya, "yb": yb,
            "desc": (f"x: y axis col {y_axis:.0f}, dashed 0 line col {zero_col:.0f}, labels -3/0/5 at "
                     f"{lab_m3:.0f}/{lab_0:.0f}/{lab_5:.0f} (misfit {mis:.3f}); y: axis row {x_axis:.0f}, "
                     f"label 0 at {lab0:.0f}, label 150 at {lab150:.0f}")}


def points(image):
    rgb = image[..., :3].astype(int)
    sat = (rgb.max(axis=2) - rgb.min(axis=2)) > 60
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
    return sorted(pts)


def read_feature(image, at, feature):
    cal = calibrate(image)
    pts = points(image)
    if len(pts) != len(at):
        return [{"x": g, "y": None, "note": f"found {len(pts)} round points, expected {len(at)}"} for g in at]
    out = []
    for g, (c, r, d) in zip(at, pts):
        q = d / 4.0
        if feature == "gs":
            vals = [float(np.polyval(f, cc)) for f in (cal["fa"], cal["fb"]) for cc in (c - q, c, c + q)]
            y = float(np.polyval(cal["fa"], c) + np.polyval(cal["fb"], c)) / 2.0
            lo, hi = min(vals) - cal["xmis"], max(vals) + cal["xmis"]
        else:
            vals = [float(np.polyval(f, rr)) for f in (cal["ya"], cal["yb"]) for rr in (r - q, r, r + q)]
            y = float(np.polyval(cal["ya"], r) + np.polyval(cal["yb"], r)) / 2.0
            lo, hi = min(vals), max(vals)
        out.append({"x": g, "y": y, "lo": lo, "hi": hi, "px": [c, r],
                    "note": f"point centre col {c:.0f}, row {r:.0f}, diameter {d} px; {cal['desc']}"})
    return out
