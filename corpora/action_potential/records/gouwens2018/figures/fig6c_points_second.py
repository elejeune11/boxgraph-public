"""Fig. 6c, second reading: every slate-teal point, by fitting a stack of semi-transparent discs.

The points are a 300 dpi raster inside the page, all of one size and one opacity, so where n discs
overlap the paper shows through as (1 - opacity)^n. The picture is taken back to its own pixels, turned
into that transmission, and explained by as few equal discs as it needs: discs are added where they
lower the misfit most, all centres are refined together, and discs that are not needed are dropped.
"""
import numpy as np
from scipy.signal import fftconvolve
from scipy.sparse import csc_matrix, csr_matrix
from scipy.sparse.linalg import spsolve
from scipy.special import erfc

BLOCK = 8            # crop pixels (2400 dpi) per pixel of the embedded raster (300 dpi)
X_TICKS = [0.0, 1.0, 2.0, 3.0]                # tick labels, left to right
Y_TICKS = [1.0, 0.75, 0.5, 0.25, 0.0]         # tick labels, top to bottom
MIN_GAIN = 60.0      # misfit a disc must remove (in noise variances; neighbouring pixels are correlated)


def runs(mask):
    e = np.flatnonzero(np.diff(np.concatenate(([0], mask.astype(int), [0]))))
    return [(a, b - 1) for a, b in zip(e[::2], e[1::2])]


def axes(image):
    """Tick centres from the black ink, and a straight line through them: (slope, intercept, rms px)."""
    dark = image.max(axis=2) < 60
    n = dark.shape[1]
    row = max(runs(dark[:, 500:].sum(axis=1) > 0.6 * n), key=lambda r: r[1] - r[0])
    col = max(runs(dark[:, 450:700].sum(axis=0) > 0.8 * (row[1] - 100)), key=lambda r: r[1] - r[0])
    left = col[0] + 450
    xt = [(a + b) / 2 for a, b in runs(dark[row[1] + 35, :]) if a >= left - 3 and 15 < b - a < 40]
    yt = [(a + b) / 2 for a, b in runs(dark[:, left - 35]) if b <= row[1] + 3 and 15 < b - a < 40]
    if len(xt) != 4 or len(yt) != 5:
        raise ValueError(f"tick marks not found: {xt} {yt}")
    out = []
    for px, val in ((xt, X_TICKS), (yt, Y_TICKS)):
        k = np.polyfit(px, val, 1)
        rms = float(np.sqrt(np.mean((np.polyval(k, px) - val) ** 2)) / abs(k[0]))
        out.append((k[0], k[1], rms))
    return out[0], out[1], row[0], left + col[1] - col[0]


def transmission(image, axis_row, axis_col):
    """The raster's own pixels as the share of paper white showing through, with weights."""
    h, w = image.shape[0] // BLOCK, image.shape[1] // BLOCK
    im = image[:h * BLOCK, :w * BLOCK].astype(float).reshape(h, BLOCK, w, BLOCK, 3)
    im = im[:, 2:6, :, 2:6].mean(axis=(1, 3))      # the middle of each raster pixel
    g = im.mean(axis=2)
    red = (im[..., 0] > im[..., 1] + 12) & (im[..., 0] > im[..., 2] + 12)
    r0, c1 = axis_row // BLOCK, axis_col // BLOCK + 2
    area = np.zeros((h, w), bool)
    area[:r0, c1:] = True
    ink = area & ~red & (g < 80)
    dark = np.median(im[ink & (g <= np.percentile(g[ink], 40))], axis=0)   # many discs deep
    v = 255.0 - dark
    t = ((im - dark) @ v) / (v @ v)
    # JPEG noise: small where flat and dark, larger in light tones and at edges
    gy, gx = np.gradient(t)
    sigma = 0.007 + 0.010 * np.clip(t, 0, 1) ** 0.5 + 0.10 * np.hypot(gx, gy)
    weight = np.where(area, 1 / sigma, 0.0)
    rr, cc = np.nonzero(red & area)
    if len(rr):                                    # the red dot and its colour halo tell nothing
        keep = np.hypot(rr - np.median(rr), cc - np.median(cc)) < 12
        cy, cx = rr[keep].mean(), cc[keep].mean()
        yy, xx = np.mgrid[:h, :w]
        weight[np.hypot(yy - cy, xx - cx) < 8.0] = 0
        reddot = (cx, cy)
    else:
        reddot = None
    return t, weight, reddot


class Discs:
    def __init__(self, t, w):
        self.t, self.w = t, w
        self.h, self.n = t.shape
        self.r, self.s, self.a = 8.0, 0.45, 0.80
        self.p = np.zeros((0, 2))

    def cov(self, x, y, grad=False):
        """Coverage of a disc in a window round it (slices, coverage, d/dx, d/dy, d/dr)."""
        R = int(self.r + 4)
        c0, r0 = max(int(x) - R, 0), max(int(y) - R, 0)
        sl = (slice(r0, min(int(y) + R + 2, self.h)), slice(c0, min(int(x) + R + 2, self.n)))
        yy, xx = np.mgrid[sl]
        dx, dy = xx - x, yy - y
        d = np.hypot(dx, dy) + 1e-9
        k = 0.5 * erfc((d - self.r) / (self.s * 2 ** 0.5))
        if not grad:
            return sl, k
        g = np.exp(-0.5 * ((d - self.r) / self.s) ** 2) / (self.s * (2 * np.pi) ** 0.5)
        return sl, k, g * dx / d, g * dy / d, g

    def model(self):
        m = np.ones_like(self.t)
        for x, y in self.p:
            sl, k = self.cov(x, y)
            m[sl] *= 1 - self.a * k
        return m

    def cost(self, m):
        return float((((self.t - m) * self.w) ** 2).sum())

    def refine(self, steps=6, shape=False):
        lam = 1e-2
        m = self.model()
        c = self.cost(m)
        for _ in range(steps):
            n = len(self.p)
            idx = np.arange(self.t.size).reshape(self.t.shape)
            val, row, col = [], [], []
            for i, (x, y) in enumerate(self.p):
                sl, k, gx, gy, gr = self.cov(x, y, True)
                f = -self.a * m[sl] / (1 - self.a * k) * self.w[sl]
                q = idx[sl].ravel()
                parts = [(2 * i, f * gx), (2 * i + 1, f * gy)]
                if shape:
                    parts += [(2 * n, f * gr), (2 * n + 1, f * k / self.a)]
                for j, v in parts:
                    val.append(v.ravel())
                    row.append(q)
                    col.append(np.full(len(q), j))
            J = csr_matrix((np.concatenate(val), (np.concatenate(row), np.concatenate(col))),
                           shape=(self.t.size, 2 * n + 2 * shape))     # repeated entries are summed
            A = (J.T @ J).toarray()
            b = J.T @ ((self.t - m) * self.w).ravel()
            old = (self.p.copy(), self.r, self.a)
            done = False
            for _try in range(5):
                dg = np.diag(A)
                st = spsolve(csc_matrix(A + np.diag(lam * dg + 1.0)), b)     # few discs touch: mostly zeros
                self.p = old[0] + np.clip(st[:2 * n], -1.5, 1.5).reshape(-1, 2)
                if shape:
                    self.r, self.a = old[1] + st[2 * n], old[2] + st[2 * n + 1]
                m2 = self.model()
                c2 = self.cost(m2)
                if c2 < c:
                    done = c - c2 < 1e-3 * c
                    m, c, lam = m2, c2, lam / 4
                    break
                self.p, self.r, self.a = old
                lam *= 6
            else:
                break
            if done:
                break
        self.A = A
        return c

    def gain(self, m, near=slice(None)):
        """How much the misfit falls if one more disc is put at each pixel (of the window `near`)."""
        R = int(self.r + 3)
        yy, xx = np.mgrid[-R:R + 1, -R:R + 1]
        k = self.a * 0.5 * erfc((np.hypot(xx, yy) - self.r) / (self.s * 2 ** 0.5))
        m, t, w2 = m[near], self.t[near], self.w[near] ** 2
        return -(fftconvolve(2 * (t - m) * m * w2, k, "same") + fftconvolve(m * m * w2, k * k, "same"))

    def gain_without(self, g, m, i):
        """The gain map `g` of the whole model, redone only where taking disc i out (model m) changes it."""
        R = int(self.r + 3)
        x, y = (int(v) for v in self.p[i])
        reach = R + int(self.r + 4) + 3            # a new disc further away than this does not touch disc i
        r0, r1 = max(y - reach, 0), min(y + reach + 1, self.h)
        c0, c1 = max(x - reach, 0), min(x + reach + 1, self.n)
        R0, C0 = max(r0 - R, 0), max(c0 - R, 0)
        part = self.gain(m, (slice(R0, r1 + R), slice(C0, c1 + R)))
        g = g.copy()
        g[r0:r1, c0:c1] = part[r0 - R0:r1 - R0, c0 - C0:c1 - C0]
        return g

    def add(self, most=100):
        g = self.gain(self.model())
        n = 0
        while n < most:
            r, c = np.unravel_index(np.argmax(g), g.shape)
            if g[r, c] < MIN_GAIN:
                break
            self.p = np.vstack([self.p, [c, r]])
            n += 1
            yy, xx = np.mgrid[:self.h, :self.n]
            g[np.hypot(yy - r, xx - c) < 2.2 * self.r] = -1
        return n

    def move(self):
        """Take each disc out and put it back where it helps most, if that is a better place."""
        n = 0
        full = self.model()
        whole = self.gain(full)
        for i in range(len(self.p)):
            m, now = self.without(full, i)
            g = self.gain_without(whole, m, i)
            r, c = np.unravel_index(np.argmax(g), g.shape)
            if g[r, c] > now + 15:
                self.p[i] = (c, r)
                n += 1
                full = self.model()
                whole = self.gain(full)
        return n

    def without(self, full, i):
        """The model with disc i taken out, and how much worse the misfit is then."""
        sl, k = self.cov(*self.p[i])
        m = full.copy()
        m[sl] /= 1 - self.a * k
        w2, t = self.w[sl] ** 2, self.t[sl]
        return m, float((((t - m[sl]) ** 2 - (t - full[sl]) ** 2) * w2).sum())

    def worth(self):
        full = self.model()
        return np.array([self.without(full, i)[1] for i in range(len(self.p))])

    def drop(self):
        n = 0
        while len(self.p):
            v = self.worth()
            i = int(np.argmin(v))
            if v[i] >= MIN_GAIN:
                break
            self.p = np.delete(self.p, i, axis=0)
            n += 1
        return n


def fit(t, w):
    d = Discs(t, w)
    for k in range(40):
        n = d.add()
        if not n:
            break
        d.refine(4, shape=k in (1, 4, 8))
    best = None
    for _ in range(5):
        moved = d.move()
        d.refine(4)
        d.drop()
        while d.add(6):
            d.refine(4)
        c = d.refine(6, shape=True) + MIN_GAIN * len(d.p)
        if best is None or c < best[0] - 1:
            best = (c, d.p.copy(), d.r, d.a)
        elif not moved or c >= best[0] - 1:
            break
    d.p, d.r, d.a = best[1].copy(), best[2], best[3]
    d.refine(3)
    return d


def solve(image):
    xa, ya, axis_row, axis_col = axes(image)
    t, w, red = transmission(image, axis_row, axis_col)
    d = fit(t, w)
    # 1 sigma of each centre from the fit, with noise as large as the misfit left near the disc
    m = d.model()
    C = np.linalg.pinv(d.A + np.eye(len(d.A)))
    chi = ((t - m) * w) ** 2
    out = []
    worth = d.worth()
    for i, (x, y) in enumerate(d.p):
        sl, k = d.cov(x, y)
        q = max(float((chi[sl] * k).sum() / k.sum()), 1.0)
        # visible share: how much of its disc has at most two others over it
        alone = float((k * (m[sl] / (1 - d.a * k) > 0.03)).sum() / k.sum())
        out.append((x, y, (C[2 * i, 2 * i] * q) ** 0.5, (C[2 * i + 1, 2 * i + 1] * q) ** 0.5, alone, worth[i]))
    return xa, ya, d, t, w, red, out


def read(image, at):
    xa, ya, d, t, w, red, found = solve(np.asarray(image)[..., :3])
    rows = []
    for x, y, sx, sy, alone, _ in found:
        px, py = x * BLOCK + (BLOCK - 1) / 2, y * BLOCK + (BLOCK - 1) / 2     # centre of the raster pixel
        vx, vy = xa[0] * px + xa[1], ya[0] * py + ya[1]
        # 95%: the fit's own error (doubled: JPEG noise is correlated), a third of a raster pixel, the ticks
        e = BLOCK * float(np.hypot(4 * sy, 0.35)) + 2 * ya[2]
        ex = BLOCK * float(np.hypot(4 * sx, 0.35)) + 2 * xa[2]
        note = f"x +- {ex * abs(xa[0]):.2g}"
        if alone < 0.15:
            note += "; almost wholly under other points: position and existence uncertain"
        if red is not None and np.hypot(x - red[0], y - red[1]) < 1:
            note += "; under the red dot and centred on it: the example cell's own point, seen as a ring round the red"
        rows.append({"x": float(vx), "y": float(vy), "lo": float(vy - e * abs(ya[0])), "hi": float(vy + e * abs(ya[0])),
                     "px": [float(px), float(py)], "px_lo": float(py - e), "px_hi": float(py + e), "note": note})
    rows.sort(key=lambda r: (r["x"], r["y"]))
    return rows
