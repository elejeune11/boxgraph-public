"""Second reading of Fig. 6j: the slate-teal points, overlapping ones separated by a fit of discs.

The points are a 300 dpi picture of equal discs, 80% opaque, so n discs over a pixel let 0.2^n of the
paper white through: one, two, three and four or more are told apart, no further. The steps:
  1. axes from the tick marks (vector lines);
  2. the edge profile of a disc, measured on the discs that stand alone;
  3. as few discs as the picture needs: added where they help most, all centres refined together, and
     moved, dropped or added until nothing improves. Pixels under the axes, the identity line and the
     red and purple dots are not used;
  4. the search is repeated in different orders. Only a disc that every search finds at the same place,
     and that the picture cannot do without when its neighbours are free to move, is returned.
"""
import numpy as np
from scipy.signal import fftconvolve

BLOCK = 8                            # crop pixels (2400 dpi) per picture pixel (300 dpi)
X_TICKS = [0.0, 1.0, 2.0]            # labels, left to right
Y_TICKS = [2.0, 1.5, 1.0, 0.5, 0.0]  # labels, top to bottom
BASE = np.array([43.0, 101.0, 121.0])   # the colour many discs tend to; one disc is (85, 132, 148)
ALPHA = 0.8
R = 12                               # half-window of a disc, picture pixels
KNOTS = np.arange(5.0, 11.01, 0.25)  # distances at which the edge profile is tabulated
MIN_GAIN = 40.0                      # misfit a disc must remove to be added
NEEDED = 25.0                        # misfit that must come back when it is taken out
SAME = 1.0                           # picture pixels: the same disc in two searches
SEARCHES = 4


def runs(mask):
    e = np.flatnonzero(np.diff(np.concatenate(([0], mask.astype(int), [0]))))
    return [(a, b - 1) for a, b in zip(e[::2], e[1::2], strict=True)]


def axes(image):
    """(slope, intercept, worst misfit in px) for x and y, and the inner edges of the two axis lines."""
    dark = image.max(axis=2) < 60
    n = dark.shape[1]
    row = max(runs(dark.sum(axis=1) > 0.6 * n), key=lambda r: r[1] - r[0])
    col = max(runs(dark.sum(axis=0) > 0.75 * row[1]), key=lambda r: r[1] - r[0])
    xt = [(a + b) / 2 for a, b in runs(dark[row[1] + 30]) if 15 < b - a < 40 and a >= col[0] - 3]
    yt = [(a + b) / 2 for a, b in runs(dark[:, col[0] - 30]) if 15 < b - a < 40 and b <= row[1] + 3]
    if len(xt) != 3 or len(yt) != 5:
        raise ValueError(f"tick marks not found: {xt} {yt}")
    out = []
    for px, val in ((xt, X_TICKS), (yt, Y_TICKS)):
        k = np.polyfit(px, val, 1)
        out.append((k[0], k[1], float(np.abs(np.polyval(k, px) - val).max() / abs(k[0]))))
    return out[0], out[1], col[1], row[0]


def picture(image, xa, ya, axis_col, axis_row):
    """The share of paper white showing through each picture pixel, and its weight (1 / sigma)."""
    h, w = image.shape[0] // BLOCK, image.shape[1] // BLOCK
    im = image[:h * BLOCK, :w * BLOCK].astype(float).reshape(h, BLOCK, w, BLOCK, 3)
    im = im[:, 2:6, :, 2:6].mean(axis=(1, 3))
    v = 255 - BASE
    t = ((im - BASE) @ v) / (v @ v)
    lo, hi = t.copy(), t.copy()
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            s = np.roll(t, (a, b), (0, 1))
            lo, hi = np.minimum(lo, s), np.maximum(hi, s)
    weight = 1 / np.hypot(0.003, 0.10 * (hi - lo))       # rounding; at an edge, how well its shape is known
    yy, xx = np.mgrid[:h, :w]
    weight[(xx < axis_col // BLOCK + 2) | (yy > axis_row // BLOCK - 2)] = 0
    X = xa[0] * (xx * BLOCK + 3.5) + xa[1]
    Y = ya[0] * (yy * BLOCK + 3.5) + ya[1]
    weight[np.abs(X - Y) / 2**0.5 / xa[0] / BLOCK < 2.4] = 0        # the identity line
    dots = []
    for sel in ((im[..., 0] > 150) & (im[..., 2] < 60), (im[..., 0] > 110) & (im[..., 1] < 40) & (im[..., 2] > 100)):
        cy, cx = yy[sel].mean(), xx[sel].mean()
        weight[np.hypot(yy - cy, xx - cx) < 10] = 0
        dots.append((cx, cy))
    return t, weight, dots


class Discs:
    def __init__(self, t, w, table=None):
        self.t, self.w = t, w
        self.h, self.n = t.shape
        self.p = np.zeros((0, 2))
        self.back = np.ones_like(t)      # what discs held fixed let through
        self.table = np.interp(KNOTS, [7.4, 9.2], [1.0, 0.0]) if table is None else table

    def cov(self, x, y, grad=False):
        c0, r0 = max(int(x) - R, 0), max(int(y) - R, 0)
        sl = (slice(r0, max(int(y) + R + 2, 1)), slice(c0, max(int(x) + R + 2, 1)))
        yy, xx = np.ogrid[r0:min(sl[0].stop, self.h), c0:min(sl[1].stop, self.n)]
        dx, dy = xx - x, yy - y
        d = np.sqrt(dx * dx + dy * dy) + 1e-9
        k = np.interp(d, KNOTS, self.table)
        if not grad:
            return sl, k
        g = -(np.interp(d + 0.3, KNOTS, self.table) - np.interp(d - 0.3, KNOTS, self.table)) / 0.6
        return sl, k, g * dx / d, g * dy / d

    def model(self):
        m = self.back.copy()
        for x, y in self.p:
            sl, k = self.cov(x, y)
            m[sl] *= 1 - ALPHA * k
        return m

    def cost(self, m):
        return float((((self.t - np.minimum(m, 1)) * self.w) ** 2).sum())

    def refine(self, steps=6, free=None):
        """Levenberg-Marquardt on the centres (all, or those in `free`); returns the misfit."""
        free = np.arange(len(self.p)) if free is None else np.asarray(free, int)
        m = self.model()
        c, lam = self.cost(m), 1e-2
        n = len(free)
        self.A = np.zeros((2 * n, 2 * n))
        for _ in range(steps):
            G, b = [], np.zeros(2 * n)
            e = (self.t - np.minimum(m, 1)) * self.w
            for a, i in enumerate(free):
                sl, k, gx, gy = self.cov(*self.p[i], True)
                f = -ALPHA * m[sl] / (1 - ALPHA * k) * self.w[sl]
                G.append((sl, f * gx, f * gy))
                b[2 * a], b[2 * a + 1] = (G[-1][1] * e[sl]).sum(), (G[-1][2] * e[sl]).sum()
            A = np.zeros((2 * n, 2 * n))
            for a in range(n):
                sa = G[a][0]
                for q in range(a, n):
                    if np.abs(self.p[free[a]] - self.p[free[q]]).max() > 2 * R:
                        continue
                    sq = G[q][0]
                    r0, r1 = max(sa[0].start, sq[0].start), min(sa[0].stop, sq[0].stop, self.h)
                    c0, c1 = max(sa[1].start, sq[1].start), min(sa[1].stop, sq[1].stop, self.n)
                    if r0 >= r1 or c0 >= c1:
                        continue
                    ia = (slice(r0 - sa[0].start, r1 - sa[0].start), slice(c0 - sa[1].start, c1 - sa[1].start))
                    iq = (slice(r0 - sq[0].start, r1 - sq[0].start), slice(c0 - sq[1].start, c1 - sq[1].start))
                    for u in (0, 1):
                        for v in (0, 1):
                            s = float((G[a][1 + u][ia] * G[q][1 + v][iq]).sum())
                            A[2 * a + u, 2 * q + v] = A[2 * q + v, 2 * a + u] = s
            self.A = A
            old, better = self.p.copy(), False
            for _try in range(4):
                st = np.linalg.solve(A + np.diag(lam * np.diag(A) + 1.0), b)
                self.p = old.copy()
                self.p[free] += np.clip(st, -1.5, 1.5).reshape(-1, 2)
                m2 = self.model()
                c2 = self.cost(m2)
                if c2 < c:
                    better = c - c2 > 1e-3 * c + 0.1
                    m, c, lam = m2, c2, lam / 4
                    break
                self.p = old
                lam *= 8
            if not better:
                break
        return c

    def gain(self, m, near=None):
        """How much the misfit falls if one more disc is put at each pixel (of a window)."""
        near = (slice(None), slice(None)) if near is None else near
        yy, xx = np.mgrid[-R:R + 1, -R:R + 1]
        k = ALPHA * np.interp(np.hypot(xx, yy), KNOTS, self.table)
        m, t, w2 = m[near], self.t[near], self.w[near] ** 2
        return -(fftconvolve(2 * (t - m) * m * w2, k, "same") + fftconvolve(m * m * w2, k * k, "same"))

    def add(self, most=100, rng=None):
        g = self.gain(self.model())
        order = g if rng is None else np.where(g > MIN_GAIN, g * rng.uniform(0.6, 1.0, g.shape), g)
        n = 0
        yy, xx = np.mgrid[:self.h, :self.n]
        while n < most:
            r, c = np.unravel_index(np.argmax(order), g.shape)
            if g[r, c] < MIN_GAIN or order[r, c] < 0:
                break
            self.p = np.vstack([self.p, [c, r]])
            n += 1
            order = np.where(np.hypot(yy - r, xx - c) < 18, -1, order)
        return n

    def without(self, m, i):
        """The model with disc i taken out, and how much worse the misfit is then."""
        sl, k = self.cov(*self.p[i])
        q = m.copy()
        q[sl] /= 1 - ALPHA * k
        t, w2 = self.t[sl], self.w[sl] ** 2
        return q, float((((t - np.minimum(q[sl], 1)) ** 2 - (t - np.minimum(m[sl], 1)) ** 2) * w2).sum())

    def move(self, rng):
        """Take each disc out and put it back where it helps most, if that is a better place."""
        n, m = 0, self.model()
        for i in rng.permutation(len(self.p)):
            q, now = self.without(m, i)
            x, y = self.p[i].astype(int)
            r0, c0 = max(y - 3 * R, 0), max(x - 3 * R, 0)
            g = self.gain(q, (slice(r0, max(y + 3 * R, 1)), slice(c0, max(x + 3 * R, 1))))
            r, c = np.unravel_index(np.argmax(g), g.shape)
            if g[r, c] > now + 5:
                self.p[i] = (c + c0, r + r0)
                sl, k = self.cov(*self.p[i])
                m = q
                m[sl] *= 1 - ALPHA * k
                n += 1
        return n

    def drop(self):
        m = self.model()
        v = np.array([self.without(m, i)[1] for i in range(len(self.p))])
        while len(self.p):
            i = int(np.argmin(v))
            if v[i] >= MIN_GAIN:
                break
            m = self.without(m, i)[0]
            for j in np.flatnonzero(np.hypot(*(self.p - self.p[i]).T) < 2.5 * R):
                v[j] = self.without(m, j)[1]
            v = np.delete(v, i)
            self.p = np.delete(self.p, i, axis=0)

    def closed(self, i, steps, m):
        """Take disc i out and let its neighbours close the gap: (rise of the misfit, them, their places)."""
        near = np.flatnonzero(np.hypot(*(self.p - self.p[i]).T) < 18)
        near = near[near != i]
        pts = np.vstack([self.p[near], self.p[i:i + 1]])
        r0, c0 = (max(int(v) - R - 6, 0) for v in (pts[:, 1].min(), pts[:, 0].min()))
        r1, c1 = (max(int(v) + R + 7, 1) for v in (pts[:, 1].max(), pts[:, 0].max()))
        win = (slice(r0, r1), slice(c0, c1))
        f = Discs(self.t[win], self.w[win], self.table)
        f.p = pts - [c0, r0]
        f.back = m[win] / f.model()
        before = f.cost(m[win])
        f.p = f.p[:-1]
        after = f.refine(steps) if len(near) else f.cost(f.model())
        return after - before, near, f.p + [c0, r0]

    def merge(self):
        """Try to do with one disc fewer: take each out in turn and let its neighbours close the gap."""
        i, m = 0, self.model()
        while i < len(self.p):
            if self.without(m, i)[1] < 1500:
                rise, near, places = self.closed(i, 4, m)
                if rise < MIN_GAIN:
                    self.p[near] = places
                    self.p = np.delete(self.p, i, axis=0)
                    m = self.model()
                    continue
            i += 1


def profile(t, w):
    """The coverage of a disc against distance from its centre, from the discs that stand alone."""
    yy, xx = np.mgrid[-R:R + 1, -R:R + 1]
    d = np.hypot(yy, xx)
    inside, ring = d < 6.3, (d > 10.5) & (d < 11.5)
    cen = []
    for r in range(R, t.shape[0] - R):
        for c in range(R, t.shape[1] - R):
            if abs(t[r, c] - 0.2) < 0.02:
                q, s = t[r - R:r + R + 1, c - R:c + R + 1], w[r - R:r + R + 1, c - R:c + R + 1]
                if (np.abs(q[inside] - 0.2) < 0.02).all() and (q[ring] > 0.97).all() and (s[d < 11.5] > 0).all():
                    cen.append((c, r))
    groups = []
    for p in cen:
        for q in groups:
            if np.hypot(q[0][0] - p[0], q[0][1] - p[1]) < 6:
                q.append(p)
                break
        else:
            groups.append([p])
    alone = np.zeros_like(w)
    rr, cc = np.mgrid[:t.shape[0], :t.shape[1]]
    f = Discs(t, alone)
    f.p = np.array([np.mean(q, axis=0) for q in groups])
    for x, y in f.p:
        z = np.hypot(cc - x, rr - y) < 11.3
        alone[z] = 1 / 0.02
    for _ in range(5):
        f.refine(8)
        rows, rhs = [], []
        for x, y in f.p:
            z = np.hypot(cc - x, rr - y)
            s = (z < 11) & (t < 0.998)
            dist = z[s]
            rows.append(np.array([np.interp(dist, KNOTS, e) for e in np.eye(len(KNOTS))]).T)
            rhs.append((1 - t[s]) / ALPHA)
        tie = np.zeros((2, len(KNOTS)))
        tie[0, 0], tie[1, -1] = 100, 100
        smooth = 0.5 * np.diff(np.eye(len(KNOTS)), 2, axis=0)
        M = np.vstack([*rows, tie, smooth])
        z = np.concatenate([*rhs, [100, 0], np.zeros(len(smooth))])
        f.table = np.linalg.lstsq(M, z, rcond=None)[0]
        # outside the edge the picture is clipped at paper white: a cubic's overshoot there mirrors the inner one
        edge = float(np.interp(-0.5, -f.table[8:17], KNOTS[8:17]))
        mirror = 1 - np.interp(2 * edge - KNOTS, KNOTS, f.table)
        f.table = np.where(KNOTS > edge + 0.6, mirror, f.table)
        f.table[0], f.table[-1] = 1, 0
    rms = float(np.sqrt(((np.minimum(f.model(), 1) - t)[alone > 0] ** 2).mean()))
    return f.table, len(f.p), rms


def search(t, w, table, seed):
    rng = np.random.default_rng(seed)
    f = Discs(t, w, table)
    for _ in range(40):
        if not f.add(rng=rng if seed else None):
            break
        f.refine(3)
    best = None
    for _ in range(6):
        moved = f.move(rng)
        f.refine(4)
        f.drop()
        while f.add(6):
            f.refine(3)
        f.merge()
        c = f.refine(6) + MIN_GAIN * len(f.p)
        if best is None or c < best[0] - 1:
            best = (c, f.p.copy())
        elif not moved or c >= best[0] - 1:
            break
    f.p = best[1]
    f.refine(4)
    return f


def solve(image):
    xa, ya, axis_col, axis_row = axes(image)
    t, w, dots = picture(image, xa, ya, axis_col, axis_row)
    table, alone, rms = profile(t, w)
    fits = [search(t, w, table, s) for s in range(SEARCHES)]
    fits.sort(key=lambda f: f.cost(f.model()) + MIN_GAIN * len(f.p))
    return xa, ya, t, w, dots, (alone, rms), fits


def agreed(fits):
    """Discs of the best search that all others hold too: (index, places in every search)."""
    out = []
    pools = [f.p.copy() for f in fits[1:]]
    for i, p in enumerate(fits[0].p):
        places = [p]
        for pool in pools:
            if len(pool):
                d = np.hypot(*(pool - p).T)
                j = int(np.argmin(d))
                if d[j] < SAME:
                    places.append(pool[j].copy())
                    pool[j] = 1e6            # each disc answers for one
        if len(places) == len(fits):
            out.append((i, np.array(places)))
    return out


def read(image, at):
    xa, ya, t, w, dots, _, fits = solve(np.asarray(image)[..., :3])
    f = fits[0]
    f.refine(3)
    C = np.linalg.pinv(f.A + np.eye(len(f.A)))
    m = f.model()
    chi = ((t - np.minimum(m, 1)) * w) ** 2
    rows = []
    for i, places in agreed(fits):
        s = f.closed(i, 6, m)[0]
        if s < NEEDED:
            continue
        x, y = f.p[i]
        sl, k = f.cov(x, y)
        q = max(float((chi[sl] * k).sum() / max(k.sum(), 1e-9)), 1.0)
        spread = np.abs(places - places[0]).max(axis=0)
        # 95%: the fit's error (doubled), the scatter of the searches, a third of a picture pixel, the ticks
        ex, ey = (BLOCK * float(np.sqrt((4 * (C[2 * i + a, 2 * i + a] * q) ** 0.5) ** 2 + spread[a] ** 2 + 0.35 ** 2))
                  + 2 * k2[2] for a, k2 in ((0, xa), (1, ya)))
        px, py = x * BLOCK + 3.5, y * BLOCK + 3.5
        vy = ya[0] * py + ya[1]
        rows.append({"x": float(xa[0] * px + xa[1]), "y": float(vy),
                     "lo": float(vy - ey * abs(ya[0])), "hi": float(vy + ey * abs(ya[0])),
                     "px": [float(px), float(py)], "px_lo": float(py - ey), "px_hi": float(py + ey),
                     "note": f"x +- {ex * abs(xa[0]):.2g}; misfit rises by {s:.0f} without it"})
    rows.sort(key=lambda r: (r["x"], r["y"]))
    return rows
