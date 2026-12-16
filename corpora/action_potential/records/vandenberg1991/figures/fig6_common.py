"""Fig. 6 (p. 11), panels A and B: filled circles joined by a smooth line, on open axes.

The y axis is the longest dark column, the x axis the longest dark row; ticks stick out
beyond them (left of the y axis, below the x axis). x ticks are -70, -60, ..., -10 mV from
the left; y ticks are 0, step, 2 step, ... from the bottom (step as printed on the panel).
"""
import numpy as np
from scipy import ndimage


def _centers(flags):
    out, start = [], None
    for i, f in enumerate(list(flags) + [False]):
        if f and start is None:
            start = i
        if not f and start is not None:
            out.append((start + i - 1) / 2.0)
            start = None
    return out


def read_panel(image, y_step):
    m = image.astype(float).mean(axis=2) < 128
    h, w = m.shape
    ycol = int(np.argmax(m.sum(axis=0)[: w // 2]))
    xrow = h // 2 + int(np.argmax(m.sum(axis=1)[h // 2:]))
    # axis line edges
    c0 = ycol
    while m[h // 2, c0 - 1]:
        c0 -= 1
    r1 = xrow
    while m[r1 + 1, w // 2]:
        r1 += 1
    # y ticks: dark just left of the y axis
    band = m[:, c0 - 22: c0 - 6]
    yt = [c for c in _centers(band.sum(axis=1) >= band.shape[1] - 1) if c < xrow + 10]
    # the x axis is y = 0; each tick is a whole number of steps above it
    dy_t = float(np.median(-np.diff(sorted(yt, reverse=True))))
    yv = [round((xrow - c) / dy_t) * y_step for c in yt]
    py = np.polyfit(yt, yv, 1)
    y_mis = float(np.max(np.abs(np.polyval(py, yt) - yv)))
    # x ticks: dark just below the x axis; the y axis stands at -70 mV
    bandx = m[r1 + 6: r1 + 22, :]
    xt = sorted(c for c in _centers(bandx.sum(axis=0) >= bandx.shape[0] - 1) if c > c0 + 20)
    dx_t = float(np.median(np.diff(xt)))
    xv = [-70.0 + 10.0 * round((c - ycol) / dx_t) for c in xt]
    px = np.polyfit(xt, xv, 1)
    x_mis = float(np.max(np.abs(np.polyval(px, xt) - xv)))
    # markers: opening with a disk wider than the joining line removes the line and the axes
    inner = m.copy()
    inner[:, : c0 + 30] = False
    inner[xrow - 30:, :] = False
    yy, xx = np.mgrid[-15:16, -15:16]
    opened = ndimage.binary_opening(inner, structure=(xx ** 2 + yy ** 2) <= 15 ** 2)
    lab, n = ndimage.label(opened)
    out = []
    for k, sl in enumerate(ndimage.find_objects(lab), start=1):
        hh, ww = sl[0].stop - sl[0].start, sl[1].stop - sl[1].start
        if ww < 40 or hh < 40:
            continue
        rr, cc = ndimage.center_of_mass(lab == k)
        x = float(np.polyval(px, cc))
        y = float(np.polyval(py, rr))
        dy = float(abs(py[0]) * hh * 0.1 + y_mis)
        out.append({"x": x, "y": y, "lo": y - dy, "hi": y + dy, "px": [float(cc), float(rr)],
                    "note": f"marker {ww}x{hh} px, centre of mass; interval 10% of marker height "
                            f"plus calibration misfit (x {x_mis:.2f} mV, y {y_mis:.4f})"})
    return sorted(out, key=lambda p: p["x"])
