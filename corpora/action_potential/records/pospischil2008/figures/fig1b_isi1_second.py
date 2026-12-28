"""Second, independent reading of Fig. 1b: the red '1st spike' line.

The line is drawn as straight segments between the injected currents, so each segment's centre
line is fitted over its interior and evaluated at the vertex; two adjoining segments give two
estimates of the same vertex.
"""
import numpy as np
from scipy import ndimage

X_LABELS = [0.2, 0.4, 0.6, 0.8]              # printed under the x ticks, left to right
Y_LABELS = [250, 200, 150, 100, 50, 0]       # printed beside the y ticks, top to bottom


def _centres(mask):
    """Centre of each run of True."""
    idx = np.flatnonzero(mask)
    runs = np.split(idx, np.flatnonzero(np.diff(idx) > 3) + 1)
    return [float(r.mean()) for r in runs if len(r)]


def _axis(pixels, labels):
    if len(pixels) != len(labels):
        raise ValueError(f"{len(pixels)} ticks found for {len(labels)} labels: {pixels}")
    slope, offset = np.polyfit(labels, pixels, 1)
    misfit = float(np.max(np.abs(np.polyval([slope, offset], labels) - pixels)))
    return float(slope), float(offset), misfit


def read(image, at):
    im = np.asarray(image)[..., :3].astype(int)
    dark = im.max(axis=2) < 130

    # Axis lines: the longest dark column and the longest dark row.
    left = int(np.argmax(dark.sum(axis=0)))
    bottom = int(np.argmax(dark.sum(axis=1)))
    # y ticks run right from the axis, before the legend; x ticks run up from the axis.
    ypx = _centres(dark[:, left + 8:left + 28].all(axis=1))
    xpx = _centres(dark[bottom - 80:bottom - 10].all(axis=0))
    sx, ox, misx = _axis(xpx, X_LABELS)
    sy, oy, misy = _axis(ypx, Y_LABELS)

    red = (im[..., 0] > 170) & (im[..., 1] < 90) & (im[..., 2] < 90)
    # Keep the line itself: the largest connected red shape. This leaves out the legend's sample and
    # stray reddish pixels where curves of other colours cross.
    shapes, _ = ndimage.label(red, structure=np.ones((3, 3)))
    sizes = np.bincount(shapes.ravel())
    sizes[0] = 0
    rows, cols = np.nonzero(shapes == int(np.argmax(sizes)))

    knots = [0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8]
    segments = []
    for a, b in zip(knots[:-1], knots[1:]):
        lo, hi = ox + sx * a + 25, ox + sx * b - 25     # clear of the vertices' round joins
        c = np.arange(int(np.ceil(lo)), int(hi))
        r = np.array([rows[cols == k].mean() if np.any(cols == k) else np.nan for k in c])
        ok = np.isfinite(r)
        fit = np.polyfit(c[ok], r[ok], 1)
        keep = ok & (np.abs(np.polyval(fit, c) - r) < 3)
        fit = np.polyfit(c[keep], r[keep], 1)
        rms = float(np.sqrt(np.mean((np.polyval(fit, c[keep]) - r[keep]) ** 2)))
        segments.append((fit, rms))

    out = []
    for x in at:
        px = ox + sx * x
        near = [s for s, a, b in zip(segments, knots[:-1], knots[1:]) if a - 1e-9 <= x <= b + 1e-9]
        if not near:
            out.append({"x": x, "y": None, "note": "outside the plotted line"})
            continue
        est = [float(np.polyval(f, px)) for f, _ in near]
        row = float(np.mean(est))
        # 95% half width in pixels: disagreement of the segments, x and y calibration, edge blur.
        steep = max(abs(float(f[0])) for f, _ in near)
        half = float(np.sqrt(((max(est) - min(est)) / 2) ** 2 + (steep * max(misx, 1.0)) ** 2
                             + max(misy, 1.0) ** 2 + (2 * max(s for _, s in near)) ** 2 + 1.0))
        out.append({"x": x, "y": (row - oy) / sy,
                    "lo": (row + half - oy) / sy, "hi": (row - half - oy) / sy,
                    "px": [px, row], "px_lo": row - half, "px_hi": row + half,
                    "note": f"segments {[round(e, 1) for e in est]}; tick misfit x {misx:.2f} px, y {misy:.2f} px"})
    return out
