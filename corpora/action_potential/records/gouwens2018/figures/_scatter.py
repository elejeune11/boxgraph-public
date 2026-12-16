"""Scatter plots read point by point (Supplementary Fig. 2, page 22; Fig. 6c, e, f, i, j, page 9;
Fig. 3c, page 6). Each reading returns every point it can place, x its horizontal value and y its
vertical value. Where many markers pile up (the dense cores of Fig. 3c and 6) the split into k
centres is only approximate and some markers are not counted at all: these readings are partial and
are not used for any count or statistic.

Calibration by the tick marks (_fi.calibrate_ticks: ticks below the x axis and left of the y axis,
matched in order to the printed labels, straight-line fit, largest misfit added).
Points: pixels of the marker colour (blue: b > r + 40, b > 120; teal: b > r + 12, g > r + 8, max -
min > 12, max < 200; red: r > g + 50, r > b + 40; setb: b > r + 30, max - min > 25) right of the y axis and above the x
axis; connected blobs. The area of one marker is the median blob area; a blob of about k marker areas
(k = its area / one marker - 0.3, rounded up, since overlapping markers cover less than k areas) holds k overlapping markers and is split into k centres by k-means
on its pixel coordinates (started along the blob's longest axis; deterministic). A single marker's
centre is its centroid, interval +-3 px plus the misfit; a centre from a split blob gets +-(marker
radius / 2) px plus the misfit, and its note says so."""
import importlib.util
from pathlib import Path

import numpy as np
from scipy import ndimage

_spec = importlib.util.spec_from_file_location("_fi", Path(__file__).with_name("_fi.py"))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)


def _kmeans(pts, k):
    c = pts.mean(axis=0)
    u, s, vt = np.linalg.svd(pts - c, full_matrices=False)
    proj = (pts - c) @ vt[0]
    qs = np.quantile(proj, (np.arange(k) + 0.5) / k)
    cent = np.array([c + q * vt[0] for q in qs])
    for _ in range(50):
        d = ((pts[:, None, :] - cent[None, :, :]) ** 2).sum(axis=2)
        lab = d.argmin(axis=1)
        new = np.array([pts[lab == j].mean(axis=0) if np.any(lab == j) else cent[j] for j in range(k)])
        if np.allclose(new, cent):
            break
        cent = new
    return cent


def read(image, at, xlabels, ylabels, color="blue", legend=False, ticks=True):
    # Fig. 3c has no tick marks: there the centres of the tick labels are used (_fi.calibrate)
    cal = F.calibrate_ticks(image, xlabels, ylabels) if ticks else F.calibrate(image, xlabels, ylabels, zero_on_axis=False)
    rgb = image[..., :3].astype(int)
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    sat = rgb.max(axis=2) - rgb.min(axis=2)
    if color == "blue":
        m = (b > r + 40) & (b > 120)
    elif color == "teal":  # the dark slate-teal points of Fig. 6 (the red and purple dots excluded)
        m = (b > r + 12) & (g > r + 8) & (sat > 12) & (rgb.max(axis=2) < 200)
    elif color == "red":  # Fig. 3c set A, both shades
        m = (r > g + 50) & (r > b + 40)
    elif color == "setb":  # Fig. 3c set B, both shades of blue
        m = (b > r + 30) & (sat > 25)
    else:
        raise ValueError(color)
    m[:, : cal["yax"] + 6] = False
    m[cal["a_top"] - 2:, :] = False
    if legend:
        # a legend inside the plot (Fig. 3c): its black text; its markers lie just left of the text
        dk = rgb.max(axis=2) < 90
        dk[:, : cal["yax"] + 40] = False
        dk[cal["a_top"] - 40:, :] = False
        ys, xs = np.nonzero(dk)
        if len(ys):
            m[max(ys.min() - 40, 0):ys.max() + 40, max(xs.min() - 160, 0):xs.max() + 1] = False
    lab, n = ndimage.label(m)
    areas = ndimage.sum(m, lab, range(1, n + 1))
    keep = [i + 1 for i in range(n) if areas[i] > 30]
    a1 = float(np.median([areas[i - 1] for i in keep]))
    rad = np.sqrt(a1 / np.pi)
    out = []
    for i in keep:
        ys, xs = np.nonzero(lab == i)
        # overlapping markers cover less than k marker areas: a blob more than 1.3 markers is two, etc.
        k = max(1, int(np.ceil(areas[i - 1] / a1 - 0.3)))
        if k == 1:
            cents, px_err, note = [(xs.mean(), ys.mean())], 3.0, "single marker"
        else:
            cc = _kmeans(np.column_stack([xs, ys]).astype(float), k)
            cents, px_err, note = [tuple(c) for c in cc], rad / 2, f"one of {k} overlapping markers (split blob)"
        for cx, cy in cents:
            x = float(np.polyval(cal["fx"], cx))
            y = float(np.polyval(cal["fy"], cy))
            dy = px_err * abs(cal["fy"][0]) + cal["ymis"]
            out.append({"x": x, "y": y, "lo": y - dy, "hi": y + dy, "px": [float(cx), float(cy)],
                        "note": f"{note}; x +-{px_err * abs(cal['fx'][0]) + cal['xmis']:.3g}"})
    return sorted(out, key=lambda q: (q["x"], q["y"]))
