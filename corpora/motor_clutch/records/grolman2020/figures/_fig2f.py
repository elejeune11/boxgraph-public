"""Fig. 2F (PDF p. 3): plasticity (irreversible creep / total creep, linear 0.1-0.8) against
stress (Pa, linear 0-40) for the non-binding (black), dynamic (red) and covalent (blue) gels:
square markers joined by lines, with vertical error bars.

Everything comes from the image: the axes are the longest dark column and row; the major
ticks are the three-pixel-long marks (minor ones are one pixel); they are matched, in order,
to the printed labels 0.1 ... 0.8 (y) and 0, 10, ..., 40 (x).  Markers are the solid squares
of the series colour that survive a 3x3 opening and are joined to the series line (the legend
symbols are not); the error bar is the run of the series colour above and below the marker
along its centre column.  This figure is drawn cleanly (vector art rasterised at 110 dpi).
"""
import numpy as np
from scipy import ndimage

Y_LABELS = [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8]
X_LABELS = [0, 10, 20, 30, 40]


def _groups(idx):
    out = []
    for i in idx:
        if out and i - out[-1][-1] <= 1:
            out[-1].append(i)
        else:
            out.append([i])
    return out


def calibrate(image):
    g = image.astype(float).mean(axis=2)
    dark = g < 128
    col = int(np.argmax(dark.sum(axis=0)))
    row = int(np.argmax(dark.sum(axis=1)))
    yt = [float(np.mean(gr)) for gr in _groups(np.nonzero(g[:row + 1, col - 3] < 128)[0].tolist())]
    xt = [float(np.mean(gr)) for gr in _groups(np.nonzero(g[row + 2, col:] < 128)[0].tolist())]
    xt = [c + col for c in xt]
    if len(yt) != len(Y_LABELS) or len(xt) != len(X_LABELS):
        raise ValueError(f"ticks found: y {len(yt)}, x {len(xt)}")
    yt = sorted(yt, reverse=True)  # bottom (0.1) first
    ay, by = np.polyfit(yt, Y_LABELS, 1)
    ax, bx = np.polyfit(xt, X_LABELS, 1)
    ymis = float(np.max(np.abs(ay * np.array(yt) + by - np.array(Y_LABELS))))
    xmis = float(np.max(np.abs(ax * np.array(xt) + bx - np.array(X_LABELS))))
    return dict(col=col, row=row, ay=ay, by=by, ax=ax, bx=bx, ymis=ymis, xmis=xmis)


def masks(image, series):
    im = image.astype(float)
    r, g, b = im[..., 0], im[..., 1], im[..., 2]
    gray = im.mean(axis=2)
    sat = im.max(axis=2) - im.min(axis=2)
    if series == "black":
        solid = (gray < 40) & (sat < 30)
        loose = (gray < 215) & (sat < 30)
    elif series == "red":
        solid = (r > 180) & (g < 90) & (b < 90)
        loose = (r > 150) & (r - g > 60) & (r - b > 60)
    else:
        solid = (b > 180) & (r < 90) & (g < 90)
        loose = (b > 150) & (b - r > 60) & (b - g > 60)
    return solid, loose


def read(image, series):
    cal = calibrate(image)
    solid, loose = masks(image, series)
    for m in (solid, loose):
        m[:, : cal["col"] + 2] = False
        m[cal["row"] - 1:, :] = False
    core = ndimage.binary_opening(solid, structure=np.ones((3, 3)))
    lab, n = ndimage.label(core)
    llab, _ = ndimage.label(loose, structure=np.ones((3, 3)))
    lobj = ndimage.find_objects(llab)
    upp = abs(cal["ay"])
    out = []
    for sl in ndimage.find_objects(lab):
        h = sl[0].stop - sl[0].start; w = sl[1].stop - sl[1].start
        if h < 3 or w < 3 or h > 9 or w > 9:
            continue
        r0 = 0.5 * (sl[0].start + sl[0].stop - 1); c0 = 0.5 * (sl[1].start + sl[1].stop - 1)
        li = llab[int(round(r0)), int(round(c0))]
        if li == 0:
            continue
        lsl = lobj[li - 1]
        if (lsl[1].stop - lsl[1].start) <= w + 4:
            continue  # an isolated symbol: the legend, not a data point
        ci = int(round(c0))
        k = sl[0].start
        while k - 1 >= 0 and loose[k - 1, ci - 1:ci + 2].any():
            k -= 1
        top = k
        k = sl[0].stop - 1
        while k + 1 < cal["row"] - 1 and loose[k + 1, ci - 1:ci + 2].any():
            k += 1
        bot = k
        y = cal["ay"] * r0 + cal["by"]
        x = cal["ax"] * c0 + cal["bx"]
        dy = 1.0 * upp + cal["ymis"]
        hi_end = cal["ay"] * top + cal["by"]; lo_end = cal["ay"] * bot + cal["by"]
        res = {"x": float(x), "y": float(y), "lo": float(y - dy), "hi": float(y + dy),
               "px": [float(c0), float(r0)], "note": f"{series} square centre; x read to +-{abs(cal['ax']):.2f} Pa"}
        if top < sl[0].start - 1 or bot > sl[0].stop:
            res.update({"bar_lo": float(min(lo_end, y)), "bar_hi": float(max(hi_end, y)),
                        "bar_lo_outer": float(min(lo_end, y) - dy), "bar_hi_outer": float(max(hi_end, y) + dy),
                        "px_lo": float(top), "px_hi": float(bot)})
        else:
            # the bar does not show outside the marker: at most the marker's half-height
            half = 0.5 * h * upp
            res.update({"bar_lo": float(y - half), "bar_hi": float(y + half),
                        "bar_lo_outer": float(y - half - dy), "bar_hi_outer": float(y + half + dy),
                        "note": res["note"] + "; error bar hidden inside the marker: at most the marker"})
        out.append(res)
    out.sort(key=lambda d: d["x"])
    return out
