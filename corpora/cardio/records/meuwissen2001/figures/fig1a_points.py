"""Fig. 1A (PDF p. 2): scatterplot of FFR (x) against CFR (y), one filled black dot per lesion (n = 150
printed in the legend). The figure is a scanned raster; it is rendered at 1200 dpi.

Calibration, all from the image (ink is gray < 128):
- the y axis is the leftmost group of columns with ink over half the height; the x axis the lowest group
  of rows with ink over half the width.
- x ticks: columns where ink hangs below the x axis by at least half the longest such run; grouped and
  matched left to right to 0.0, 0.1, ..., 1.0 (labels are printed at 0.0, 0.2, ... 1.0, with one minor
  tick between). y ticks: rows where ink stands left of the y axis, matched bottom to top to 0, 0.5, ..., 6
  (labels at the integers, a minor tick between). The lowest y tick lies on the x axis line and is
  taken there. Straight-line fits; the largest misfit in pixels is reported and added to every interval.
Dots:
- the long straight lines inside the box (frame and the cut-off lines FFR 0.75 and CFR 2.0) are removed
  and bridged where ink lies on both sides (a dot crossed by a line is kept whole).
- connected blobs whose distance-transform maximum is at least half the typical dot radius are dots;
  thinner blobs (letters of 'Group A', 'Group B') are not.
- the single-dot area is the median area of the blobs; a blob of area k times that (rounded) holds k
  touching dots, split by k-means on its pixels (deterministic start: farthest points). Dots drawn wholly
  on top of one another cannot be told apart, so the count can be below 150.
Intervals (95%): a lone dot: centre +- (2 px + misfit); a dot split from a merged blob: +- (half a dot
radius + misfit). The interval is reported in y (CFR); x carries the same pixel uncertainty (noted).
"""
import numpy as np
from scipy import ndimage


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
    yc = _groups(np.flatnonzero(d.sum(0) > 0.5 * H))[0]
    xr = _groups(np.flatnonzero(d.sum(1) > 0.5 * W))[-1]
    below = np.array([_run(d[xr[-1] + 1:, c]) for c in range(W)])
    below[: yc[0] - 3] = 0
    xt = [float(np.mean(g)) for g in _groups(np.flatnonzero(below >= 0.25 * below.max()))]
    xa, xb, xm = _fit(xt, [0.1 * i for i in range(11)], "x axis")
    left = np.array([_run(d[r, : yc[0]][::-1]) for r in range(H)])
    left[xr[0] - 3:] = 0
    yt = [float(np.mean(g)) for g in _groups(np.flatnonzero(left >= 0.4 * left.max()))]
    yt = [t for t in yt if abs(t - float(np.mean(xr))) > 12]
    yt.append(float(np.mean(xr)))
    yt = sorted(yt, reverse=True)
    ya, yb, ym = _fit(yt, [0.5 * i for i in range(13)], "y axis")
    return dict(yc=yc, xr=xr, xa=xa, xb=xb, xm=xm, ya=ya, yb=yb, ym=ym, nx=len(xt), ny=len(yt))


def _kmeans(pts, k, iters=50):
    c = [pts[np.argmin(pts[:, 0] + pts[:, 1])]]
    while len(c) < k:
        dist = np.min([((pts - ci) ** 2).sum(1) for ci in c], axis=0)
        c.append(pts[np.argmax(dist)])
    c = np.array(c, float)
    for _ in range(iters):
        lab = np.argmin([((pts - ci) ** 2).sum(1) for ci in c], axis=0)
        new = np.array([pts[lab == j].mean(0) if np.any(lab == j) else c[j] for j in range(k)])
        if np.allclose(new, c):
            break
        c = new
    return c


def find_dots(image):
    g = np.asarray(image, float)[..., :3].mean(axis=2)
    d = g < 128
    H, W = d.shape
    cal = calibrate(d)
    m = d.copy()
    # interior: inside the frame
    x0, x1 = cal["yc"][-1] + 1, W
    rows_long = _groups(np.flatnonzero(d.sum(1) > 0.3 * W))
    cols_long = _groups(np.flatnonzero(d.sum(0) > 0.3 * H))
    top = rows_long[0][-1] + 1
    bot = cal["xr"][0]
    right = cols_long[-1][0]
    inner = np.zeros_like(m)
    inner[top:bot, x0:right] = True
    m &= inner
    pad = 3
    for grp in rows_long:
        a, b = grp[0], grp[-1]
        if a <= top or b >= bot:
            continue
        up = d[max(a - pad, 0), :]
        dn = d[min(b + pad, H - 1), :]
        m[a:b + 1, :] = (up & dn)[None, :] & inner[a:b + 1, :]
    for grp in cols_long:
        a, b = grp[0], grp[-1]
        if a <= x0 or b >= right:
            continue
        lf = d[:, max(a - pad, 0)]
        rt = d[:, min(b + pad, W - 1)]
        m[:, a:b + 1] = (lf & rt)[:, None] & inner[:, a:b + 1]
    m = ndimage.binary_opening(m, structure=np.ones((5, 5)))
    lab, n = ndimage.label(m)
    dt = ndimage.distance_transform_edt(m)
    objs = ndimage.find_objects(lab)
    blobs = []
    for i, sl in enumerate(objs, start=1):
        sub = lab[sl] == i
        blobs.append((i, sl, int(sub.sum()), float(dt[sl][sub].max())))
    rmax = np.median([b[3] for b in blobs if b[2] > 200])
    dots_b = [b for b in blobs if b[3] >= 0.5 * rmax]
    a1 = float(np.median([b[2] for b in dots_b]))
    r1 = float(np.sqrt(a1 / np.pi))
    dots = []
    for i, sl, area, _ in dots_b:
        rr, cc = np.nonzero(lab[sl] == i)
        pts = np.stack([cc + sl[1].start, rr + sl[0].start], axis=1).astype(float)
        k = max(1, int(round(area / a1)))
        if k == 1:
            dots.append((pts[:, 0].mean(), pts[:, 1].mean(), False, area / a1))
        else:
            for c in _kmeans(pts, k):
                dots.append((c[0], c[1], True, area / a1))
    return cal, dots, r1, a1


def read(image, at):
    cal, dots, r1, a1 = find_dots(image)
    out = []
    mis = max(cal["xm"], cal["ym"])
    for col, row, merged, ratio in sorted(dots):
        x = cal["xa"] + cal["xb"] * col
        y = cal["ya"] + cal["yb"] * row
        hp = (0.5 * r1 if merged else 2.0) + mis
        hy = hp * abs(cal["yb"])
        hx = hp * abs(cal["xb"])
        out.append({"x": float(x), "y": float(y), "lo": float(y - hy), "hi": float(y + hy),
                    "px": [float(col), float(row)], "px_lo": float(row + hp), "px_hi": float(row - hp),
                    "note": (f"{'split from a merged blob' if merged else 'lone dot'} (blob area {ratio:.2f} "
                             f"dots); x +- {hx:.3f}; dot radius {r1:.1f} px; calibration {cal['nx']} x ticks, "
                             f"{cal['ny']} y ticks, misfit {mis:.2f} px")})
    return out
