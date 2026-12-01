"""Fig. 2(B): histograms of bilayer thickness (black bars) with a fitted Gaussian (red line).

The panel is a coarse raster (about 6 px per source pixel at 1200 dpi), so the axes are found here
rather than with _kit.calibrate:
- y axis: the columns whose longest dark run is nearly the longest in the left third of the crop;
- x axis: the rows, in the lower third, whose longest dark run right of the y axis is nearly the longest;
- y ticks: rows where the source pixel just left of the y axis is dark (the axis is drawn one source pixel
  wide and the ticks one source pixel long); the x axis line, which runs past the y axis, is the 0 tick;
  matched in order to the printed labels and fitted by a straight line;
- x ticks: columns where the source pixel just below the x axis is dark, matched to 0, 1, ..., 10 nm
  (labelled every 2 nm, a tick every 1 nm) and fitted by a straight line.
A bar is a run of columns that are dark just above the x axis; x is its centre, the value the median top
of its dark run over the inner half of its columns. The red Gaussian is drawn over some bar tops; where red
pixels sit on the top edge the bar top may lie anywhere under the red line, so the interval is widened
upward by the red line's thickness. Interval: half a source pixel (3 px) + 2 px + 2 x misfit.
"""
import numpy as np


def _runs(v):
    m = np.concatenate([[False], np.asarray(v, bool), [False]]).astype(int)
    d = np.diff(m)
    return list(zip(np.flatnonzero(d == 1), np.flatnonzero(d == -1) - 1))


def _groups(idx, gap=2):
    out = []
    for i in idx:
        if out and i - out[-1][-1] <= gap:
            out[-1].append(int(i))
        else:
            out.append([int(i)])
    return out


def _longest(v):
    rr = _runs(v)
    return max([b - a + 1 for a, b in rr] or [0])


def dark(image):
    """Black or grey ink. The raster's colour is subsampled, so black bar pixels next to the red line come
    out red-tinted (e.g. 174, 0, 1); the red line itself has red >= ~200. Dark: red < 190 and green and
    blue < 130."""
    rgb = image[..., :3].astype(float)
    return (rgb[..., 0] < 190) & (rgb[..., 1] < 130) & (rgb[..., 2] < 130)


def calibrate(image, ylabels, xlabels):
    # axes and ticks are grey and partly anti-aliased (grey down to ~150): ink here is dark() or any
    # neutral pixel below 175
    rgb = image[..., :3].astype(float)
    mx, mn = rgb.max(axis=2), rgb.min(axis=2)
    dk = dark(image) | ((mx < 175) & (mx - mn < 40))
    h, w = dk.shape
    best = np.array([_longest(dk[:, c]) for c in range(w // 3)])
    ycols = np.flatnonzero(best >= 0.9 * best.max())
    yl, yr = int(ycols.min()), int(ycols.max())
    rows = range(2 * h // 3, h)
    lens = np.array([_longest(dk[r, yr + 1:]) for r in rows])
    xrows = [r for r, v in zip(rows, lens) if v >= 0.9 * lens.max()]
    xt, xb = min(xrows), max(xrows)
    pw = yr - yl + 1                      # one source pixel
    band = dk[:, yl - pw:yl]
    ty = [float(np.mean(g)) for g in _groups(np.flatnonzero(band.all(axis=1))) if len(g) <= 2 * pw + 2]
    ty = [t for t in ty if t <= xb + 2]
    ty.sort(reverse=True)
    if len(ty) != len(ylabels):
        raise RuntimeError(f"expected {len(ylabels)} y ticks, found {ty}")
    py = np.polyfit(ylabels, ty, 1)
    ymis = float(np.sqrt(np.mean((np.polyval(py, ylabels) - np.array(ty)) ** 2)))
    bandx = dk[xb + 1:xb + 1 + pw, :]
    tx = [float(np.mean(g)) for g in _groups(np.flatnonzero(bandx.all(axis=0))) if len(g) <= 2 * pw + 2]
    tx = [t for t in tx if t >= yl - 1]
    tx.sort()
    if len(tx) != len(xlabels):
        raise RuntimeError(f"expected {len(xlabels)} x ticks, found {tx}")
    px = np.polyfit(xlabels, tx, 1)
    xmis = float(np.sqrt(np.mean((np.polyval(px, xlabels) - np.array(tx)) ** 2)))
    return dict(dk=dk, yl=yl, yr=yr, xt=xt, xb=xb, pw=pw, py=py, px=px, ymis=ymis, xmis=xmis)


def read_hist(image, ylabels):
    A = calibrate(image, ylabels, list(range(0, 11)))
    dk, xt, yr = A["dk"], A["xt"], A["yr"]
    rgb = image[..., :3].astype(float)
    red = (rgb[..., 0] >= 190) & (rgb[..., 0] - rgb[..., 1] > 60)
    w = dk.shape[1]
    base = slice(xt - 4, xt - 1)
    cols = [c for c in range(yr + 3, w) if dk[base, c].all()]
    bars = [g for g in _groups(cols, gap=1) if len(g) >= 2 * A["pw"]]

    def yv(row):
        return float((row - A["py"][1]) / A["py"][0])

    def xv(col):
        return float((col - A["px"][1]) / A["px"][0])

    out = []
    tol = A["pw"] / 2.0 + 2.0 + 2 * A["ymis"]
    for g in bars:
        c0, c1 = g[0], g[-1]
        cw = c1 - c0
        tops, redw = [], []
        for c in range(c0 + cw // 4, c1 - cw // 4 + 1):
            # walk up the dark run; the red line crosses some bars diagonally: a stretch of red (or
            # red/black blend) of up to 3 source pixels with dark again above it is crossed
            r = xt - 2
            while r > 0:
                if dk[r - 1, c]:
                    r -= 1
                    continue
                k = 1
                while r - k > 0 and k <= 3 * A["pw"] and not dk[r - k, c] and red[r - k, c]:
                    k += 1
                if r - k > 0 and k > 1 and dk[r - k, c]:
                    r -= k
                    continue
                break
            tops.append(r)
            k = 0
            while r - 1 - k > 0 and red[r - 1 - k, c]:
                k += 1
            redw.append(k)
        top = float(np.median(tops))
        rw = float(np.median(redw))
        cc = (c0 + c1) / 2.0
        y = yv(top)
        res = {"x": xv(cc), "y": y, "lo": yv(top + tol), "hi": yv(top - tol - rw), "px": [cc, top],
               "note": f"bar {c1 - c0 + 1} px wide"}
        if rw > 0:
            res["note"] += f"; red fit line on the bar top ({rw:.0f} px): interval widened upward"
        out.append(res)
    return out
