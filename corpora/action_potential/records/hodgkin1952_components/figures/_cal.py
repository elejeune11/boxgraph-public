"""Shared helpers for the figure readings of hodgkin1952_components.

Everything is found in the rendered crop: the scan's tilt (boxgraph.digitize.find_skew), the
axis lines (the longest dark row and column after straightening), tick marks (short dark runs
standing off an axis line), and a regular grid through those ticks. The only numbers a reading
supplies are the printed tick labels it matched (the value of one tick and the label step).
Pixel positions are reported in the coordinates of the crop as rendered (before straightening).
"""
import math

import numpy as np
from PIL import Image
from scipy import ndimage as ndi

from boxgraph.digitize import find_skew, trace  # noqa: F401  (trace re-exported for the readings)

DEBUG = False


class Frame:
    """A straightened copy of the crop and the map back to the crop's own pixels."""

    def __init__(self, image):
        self.orig = image
        self.angle = find_skew(image)
        if abs(self.angle) >= 0.05:
            im = Image.fromarray(image).rotate(-self.angle, resample=Image.BICUBIC, fillcolor=(255, 255, 255))
            self.img = np.asarray(im).copy()
        else:
            self.angle = 0.0
            self.img = image
        self.gray = self.img.astype(float).mean(axis=2)
        self.dark = self.gray < 128
        self.H, self.W = self.dark.shape

    def back(self, c, r):
        """Straightened (column, row) -> (column, row) in the crop as rendered."""
        if self.angle == 0.0:
            return float(c), float(r)
        a = math.radians(self.angle)
        cx, cy = self.W / 2.0, self.H / 2.0
        x, y = c - cx, r - cy
        return float(cx + x * math.cos(a) + y * math.sin(a)), float(cy - x * math.sin(a) + y * math.cos(a))


def group(idx, gap=1):
    out = []
    for c in idx:
        if out and c - out[-1][-1] <= gap:
            out[-1].append(c)
        else:
            out.append([c])
    return out


def band_of(sums, centre, frac=0.6, reach=20):
    lo, hi = max(0, centre - reach), min(len(sums), centre + reach + 1)
    b = [i for i in range(lo, hi) if sums[i] > frac * sums[centre]]
    return min(b), max(b)


def regular(cands, origin, step_guess, tol=0.06):
    """Candidates on a regular grid through `origin`: returns (pixels, integer indices),
    one candidate per index (the closest to the grid)."""
    c = np.array(cands, float)
    k = np.round((c - origin) / step_guess)
    ok = np.abs(c - origin - k * step_guess) < tol * abs(step_guess)
    if ok.sum() >= 2 and len(set(k[ok])) >= 2:
        step = np.polyfit(k[ok], c[ok], 1)[0]
    else:
        step = step_guess
    k = np.round((c - origin) / step)
    res = np.abs(c - origin - k * step)
    ok = res < tol * abs(step)
    best = {}
    for ci, ki, ri in zip(c[ok], k[ok], res[ok]):
        if ki not in best or ri < best[ki][1]:
            best[ki] = (ci, ri)
    ks = sorted(best)
    return np.array([best[q][0] for q in ks]), np.array(ks, float)


def fit(px, val):
    """Least-squares line value = a*px + b; misfit = largest residual in pixels."""
    a, b = np.polyfit(px, val, 1)
    return float(a), float(b), float(np.max(np.abs(np.polyval([a, b], px) - val)) / abs(a))


def step_guess(cands, min_gap, origin, tol=0.02):
    """The grid spacing through `origin` that the most candidates fall on (within tol of the
    spacing); ties go to the wider spacing. Tried spacings: each candidate's distance from the
    origin divided by 1, 2 or 3."""
    c = np.array(sorted(cands), float)
    best = None
    for ci in c:
        for k in (1, 2, 3):
            s = abs(ci - origin) / k
            if s < min_gap:
                continue
            kk = np.round((c - origin) / s)
            n = int(np.sum(np.abs(c - origin - kk * s) < tol * s))
            if best is None or (n, s) > best:
                best = (n, s)
    if best is None:
        raise ValueError("no tick spacing found")
    return best[1]


def cross_axes(fr, tick_len, min_gap, x_step, y_step, x_origin_value=0.0, y_origin_value=0.0,
               x_range=None, y_range=None, x_px=None, y_px=None):
    """Axes that cross inside the plot (an x axis at y = y_origin_value and a y axis at
    x = x_origin_value). Ticks are dark runs at least tick_len px long standing off either
    side of an axis line. x_step, y_step: the printed label step per tick."""
    d = fr.dark
    rows, cols = d.sum(axis=1), d.sum(axis=0)
    ar = int(np.argmax(rows))
    ac = int(np.argmax(cols))
    r0, r1 = band_of(rows, ar)
    c0, c1 = band_of(cols, ac)
    # x ticks
    xt = []
    for c in range(fr.W):
        if c0 - 3 <= c <= c1 + 3:
            continue
        up = d[max(0, r0 - tick_len):r0, c].all()
        dn = d[r1 + 1:r1 + 1 + tick_len, c].all()
        if up or dn:
            xt.append(c)
    xg = [float(np.mean(g)) for g in group(xt) if len(g) <= 25]
    yt = []
    for r in range(fr.H):
        if r0 - 3 <= r <= r1 + 3:
            continue
        lf = d[r, max(0, c0 - tick_len):c0].all()
        rt = d[r, c1 + 1:c1 + 1 + tick_len].all()
        if lf or rt:
            yt.append(r)
    yg = [float(np.mean(g)) for g in group(yt) if len(g) <= 25]
    axc, ayr = 0.5 * (c0 + c1 + 1), 0.5 * (r0 + r1 + 1)
    if DEBUG:
        print("x tick candidates", [round(v) for v in xg])
        print("y tick candidates", [round(v) for v in yg])
    # x_px, y_px: approximate tick spacing in px, when the candidates leave it ambiguous
    xp, xk = regular(xg + [axc], axc, x_px if x_px else step_guess(xg, min_gap, axc))
    yp, yk = regular(yg + [ayr], ayr, -(y_px if y_px else step_guess(yg, min_gap, ayr)))
    xv = x_origin_value + xk * x_step
    yv = y_origin_value + yk * y_step
    if x_range is not None:
        m = (xv >= x_range[0] - 1e-9) & (xv <= x_range[1] + 1e-9)
        xp, xv = xp[m], xv[m]
    if y_range is not None:
        m = (yv >= y_range[0] - 1e-9) & (yv <= y_range[1] + 1e-9)
        yp, yv = yp[m], yv[m]
    ax, bx, misx = fit(xp, xv)
    ay, by, misy = fit(yp, yv)
    return {"ax": ax, "bx": bx, "misx": misx, "ay": ay, "by": by, "misy": misy,
            "xticks": list(zip(xp.tolist(), xv.tolist())), "yticks": list(zip(yp.tolist(), yv.tolist())),
            "xband": (r0, r1), "yband": (c0, c1), "nx": len(xp), "ny": len(yp)}


def x_to_col(cal, x):
    return (x - cal["bx"]) / cal["ax"]


def y_of(cal, r):
    return cal["ay"] * r + cal["by"]


def open_circles(fr, dmin, dmax, box=None, merge=None):
    """Open circles: white holes enclosed by a dark ring, round (bounding box aspect 0.7-1.4,
    filling 60-95% of it), between dmin and dmax px across. Holes a line splits are merged
    when their centres are closer than `merge` px. Returns [(col, row, diameter)]."""
    d = fr.dark
    holes = ndi.binary_fill_holes(d) & ~d
    lab, n = ndi.label(holes)
    sl = ndi.find_objects(lab)
    parts = []
    for i, s in enumerate(sl, 1):
        if s is None:
            continue
        h, w = s[0].stop - s[0].start, s[1].stop - s[1].start
        if max(h, w) > dmax or max(h, w) < 0.3 * dmin:
            continue
        cnt = int((lab[s] == i).sum())
        parts.append([s[0].start, s[0].stop - 1, s[1].start, s[1].stop - 1, cnt])
    merge = merge if merge is not None else 0.8 * dmax
    merged = []
    for b in sorted(parts, key=lambda q: q[2]):
        for m in merged:
            if (abs((m[2] + m[3]) / 2 - (b[2] + b[3]) / 2) < merge
                    and abs((m[0] + m[1]) / 2 - (b[0] + b[1]) / 2) < merge
                    and max(m[1], b[1]) - min(m[0], b[0]) <= dmax and max(m[3], b[3]) - min(m[2], b[2]) <= dmax):
                m[:] = [min(m[0], b[0]), max(m[1], b[1]), min(m[2], b[2]), max(m[3], b[3]), m[4] + b[4]]
                break
        else:
            merged.append(list(b))
    out = []
    for r0, r1, c0, c1, cnt in merged:
        h, w = r1 - r0 + 1, c1 - c0 + 1
        if not (dmin <= max(h, w) <= dmax):
            continue
        if not (0.7 <= h / w <= 1.4):
            continue
        if cnt < 0.45 * h * w:
            continue
        c, r = (c0 + c1 + 1) / 2.0, (r0 + r1 + 1) / 2.0
        if box is not None and not (box[0] <= c <= box[2] and box[1] <= r <= box[3]):
            continue
        out.append((c, r, 0.5 * (h + w)))
    return out


def crosses(fr, arm, width, thresh=0.9, box=None, min_sep=None):
    """X-shaped markers: points where both diagonals through the point are dark over
    +-arm px (fraction >= thresh, allowing `width` px of sideways slack), found by
    a diagonal-line filter; maxima closer than min_sep are merged."""
    d = fr.dark.astype(np.uint8)
    # dilate sideways so a stroke `width` px off the exact diagonal still counts
    dd = ndi.maximum_filter(d, size=width).astype(float)
    k = np.arange(-arm, arm + 1)
    H, W = d.shape
    acc1 = np.zeros((H, W))
    acc2 = np.zeros((H, W))
    for t in k:
        acc1 += np.roll(np.roll(dd, -t, axis=0), -t, axis=1)
        acc2 += np.roll(np.roll(dd, -t, axis=0), t, axis=1)
    n = len(k)
    score = np.minimum(acc1, acc2) / n
    # an X has white between its arms: the horizontal and vertical through the centre are
    # dark only near the centre
    accv = np.zeros((H, W))
    acch = np.zeros((H, W))
    for t in k:
        if abs(t) < arm * 0.5:
            continue
        accv += np.roll(d.astype(float), -t, axis=0)
        acch += np.roll(d.astype(float), -t, axis=1)
    m_off = len([t for t in k if abs(t) >= arm * 0.5])
    open_ = np.minimum(accv, acch) / m_off
    cand = (score >= thresh) & (open_ < 0.6)
    lab, nl = ndi.label(cand)
    out = []
    ang = np.radians(np.arange(0, 360, 3))
    for i, s in enumerate(ndi.find_objects(lab), 1):
        rr, cc = np.nonzero(lab[s] == i)
        r, c = rr.mean() + s[0].start + 0.5, cc.mean() + s[1].start + 0.5
        if box is not None and not (box[0] <= c <= box[2] and box[1] <= r <= box[3]):
            continue
        # ring test: on a circle of radius ~arm the ink must be at the four diagonals and
        # the ring mostly white elsewhere (at most two more crossings, a line through the X)
        rad = 1.1 * arm
        pr = np.clip(np.round(r - 0.5 + rad * np.sin(ang)).astype(int), 0, H - 1)
        pc = np.clip(np.round(c - 0.5 + rad * np.cos(ang)).astype(int), 0, W - 1)
        ring = d[pr, pc].astype(bool)
        diag_ok = all(ring[(np.abs(((np.degrees(ang) - q + 180) % 360) - 180) <= 12)].any() for q in (45, 135, 225, 315))
        nseg = int(np.sum(ring & ~np.roll(ring, 1)))
        if not diag_ok or nseg > 6 or ring.mean() > 0.45:
            continue
        out.append([c, r, float(score[s][rr, cc].max())])
    sep = min_sep if min_sep is not None else arm
    merged = []
    for p in sorted(out, key=lambda q: -q[2]):
        if all(math.hypot(p[0] - m[0], p[1] - m[1]) > sep for m in merged):
            merged.append(p)
    return [(p[0], p[1]) for p in merged]


def ncc(img, tpl):
    """Normalized cross-correlation of a template over an image (same-size output, centred)."""
    from scipy.signal import fftconvolve
    t = tpl - tpl.mean()
    tn = math.sqrt(float((t * t).sum()))
    ones = np.ones_like(tpl)
    s1 = fftconvolve(img, ones[::-1, ::-1], mode="same")
    s2 = fftconvolve(img * img, ones[::-1, ::-1], mode="same")
    n = tpl.size
    var = np.maximum(s2 - s1 * s1 / n, 1e-9)
    num = fftconvolve(img, t[::-1, ::-1], mode="same")
    return num / (np.sqrt(var) * tn)


def markers_by_template(fr, centre, half, thresh, box=None, min_sep=None):
    """Find every marker like the one at `centre` (col, row) in the straightened image: the
    template is the ink in a (2*half+1)-px square around it; matches are local maxima of the
    normalized cross-correlation above `thresh`, at least min_sep px apart.
    Returns [(col, row, score)]."""
    d = fr.dark.astype(float)
    c, r = int(round(centre[0])), int(round(centre[1]))
    tpl = d[r - half:r + half + 1, c - half:c + half + 1]
    sc = ncc(d, tpl)
    sep = min_sep if min_sep is not None else half
    mx = ndi.maximum_filter(sc, size=int(sep))
    pk = np.argwhere((sc >= thresh) & (sc == mx))
    out = []
    for rr, cc in pk:
        if box is not None and not (box[0] <= cc <= box[2] and box[1] <= rr <= box[3]):
            continue
        # refine to sub-pixel by the score-weighted centroid of the 3x3 neighbourhood
        w = sc[rr - 1:rr + 2, cc - 1:cc + 2].clip(0)
        if w.shape == (3, 3) and w.sum() > 0:
            dr = float((w.sum(axis=1) * np.array([-1, 0, 1])).sum() / w.sum())
            dc = float((w.sum(axis=0) * np.array([-1, 0, 1])).sum() / w.sum())
        else:
            dr = dc = 0.0
        out.append((cc + 0.5 + dc, rr + 0.5 + dr, float(sc[rr, cc])))
    out.sort(key=lambda p: -p[2])
    kept = []
    for p in out:
        if all(math.hypot(p[0] - q[0], p[1] - q[1]) > sep for q in kept):
            kept.append(p)
    return kept


def most_isolated(fr, pts, r_in, r_out):
    """The point whose annulus r_in..r_out holds the least ink (a marker clear of curves)."""
    d = fr.dark
    best = None
    for p in pts:
        c, r = p[0], p[1]
        r0, r1 = int(max(0, r - r_out)), int(min(fr.H, r + r_out + 1))
        c0, c1 = int(max(0, c - r_out)), int(min(fr.W, c + r_out + 1))
        yy, xx = np.mgrid[r0:r1, c0:c1]
        rho = np.hypot(yy + 0.5 - r, xx + 0.5 - c)
        m = (rho >= r_in) & (rho <= r_out)
        ink = d[r0:r1, c0:c1][m].mean()
        if best is None or ink < best[0]:
            best = (ink, p)
    return best[1]


def column_runs(mask, col):
    rows = np.nonzero(mask[:, col])[0]
    out = []
    for g in group(list(rows)):
        out.append((0.5 * (g[0] + g[-1] + 1), 0.5 * (g[-1] - g[0] + 1)))
    return out
