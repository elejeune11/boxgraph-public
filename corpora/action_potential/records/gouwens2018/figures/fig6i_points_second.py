"""Second reading of Fig. 6i: the slate-teal points, overlapping ones separated by a layered fit.

The points are printed as a 300 dpi picture of identical semi-transparent discs, so a pixel's
darkness counts the discs over it (one, two, three; four and more look alike), and each disc's
outline shows wherever fewer than about three others cover it. The steps:
  1. axes from the tick marks (vector lines), and the pixel grid of the embedded picture;
  2. free fits of the isolated discs: disc radius, resampling kernel, and the common lattice
     (the discs sit 20 pA apart, as the caption says, at a phase measured here);
  3. the set of discs on that lattice, repeats allowed, that best redraws the picture: discs are
     added, removed and moved one at a time until no such change improves the fit;
  4. only discs the picture requires are returned. Each is forbidden in turn and the discs around
     it are fitted again; if some other arrangement redraws the picture as well, it is left out.
     A site the darkness shows to hold two or more coincident discs is returned that many times.
"""
import numpy as np
from scipy.optimize import least_squares

SS = 4          # sub-samples per picture pixel
M = 23          # window of one disc, picture pixels
PAD = 3
ALPHA = 0.8     # opacity: one disc (89,112,120), two (55,83,93), three (49,77,87) on white
TEAL = np.array([47.0, 76.0, 86.0])   # the colour many discs tend to
STEP = 20.0     # pA
PENALTY = 4.0   # a disc must lower the misfit by this much to be added
NEEDED = 12.0   # rise of the misfit that counts as "the picture requires it"
CLEAR = 300.0   # a rise so large that rearranging the neighbours is not tried


def _runs(mask):
    i = np.where(mask)[0]
    if not len(i):
        return []
    cut = np.where(np.diff(i) > 1)[0]
    return [(a + b) / 2 for a, b in zip(i[np.r_[0, cut + 1]], i[np.r_[cut, len(i) - 1]], strict=True)]


def calibrate(img):
    dark = img.max(2) < 40
    axis_col = int(np.argmax(dark.mean(0)))
    axis_row = int(np.argmax(dark.mean(1)))
    left = axis_col - 1
    while dark[:, left].mean() > 0.5:
        left -= 1
    below = axis_row + 1
    while dark[below].mean() > 0.4:
        below += 1
    ys = _runs(dark[:, left - 45:left - 8].all(1))                 # 1000, 750, 500, 250, 0
    xs = [c for c in _runs(dark[below + 8:below + 40].all(0)) if c > left - 5]   # 0, 500, 1000
    if len(ys) != 5 or len(xs) != 3:
        raise ValueError(f"ticks found: y {ys}, x {xs}")
    yv, xv = np.array([1000.0, 750, 500, 250, 0]), np.array([0.0, 500, 1000])
    fx, fy = np.polyfit(xv, xs, 1), np.polyfit(yv, ys, 1)
    misfit = max(np.abs(np.polyval(fx, xv) - xs).max() / abs(fx[0]), np.abs(np.polyval(fy, yv) - ys).max() / abs(fy[0]))
    return fx, fy, misfit, left, axis_row


def grid(img):
    """Size-8 blocks of the embedded picture: phases of rows and columns, and the picture itself."""
    d = img.astype(int)
    cx = np.abs(np.diff(d, axis=1)).sum((0, 2))
    cy = np.abs(np.diff(d, axis=0)).sum((1, 2))
    px = (int(np.argmax([(cx[k::8] > 0).sum() for k in range(8)])) + 1) % 8
    py = (int(np.argmax([(cy[k::8] > 0).sum() for k in range(8)])) + 1) % 8
    g = d[py + 4::8, px + 4::8].astype(float)
    return g, px, py


def kernel(A, s, m=M):
    hi = (np.arange((m + 2 * PAD) * SS) + 0.5) / SS - PAD
    t = np.abs(hi[None] - (np.arange(m)[:, None] + 0.5)) / s
    k = np.where(t < 1, (A + 2) * t**3 - (A + 3) * t**2 + 1,
                 np.where(t < 2, A * t**3 - 5 * A * t**2 + 8 * A * t - 4 * A, 0))
    return k / k.sum(1, keepdims=True)


def disc(cx, cy, R):
    """Transmission of a disc centred at (cx, cy) in window coordinates."""
    hi = (np.arange((M + 2 * PAD) * SS) + 0.5) / SS - PAD
    d = np.hypot(hi[None] - cx, hi[:, None] - cy)
    return 1 - ALPHA * np.clip((R - d) * SS + 0.5, 0, 1)


class Fit:
    def __init__(self, img):
        self.fx, self.fy, self.misfit, left, axis_row = calibrate(img)
        self.g, self.px, self.py = grid(img)
        self.nr, self.nc = self.g.shape[:2]
        self.phase = (0.0, 0.0)
        g = self.g
        rr, cc = np.mgrid[:self.nr, :self.nc]
        # what the discs cannot explain: the axes, the identity line, the red and purple dots
        x0, y0 = (left - self.px) / 8, (axis_row - self.py) / 8
        self.ok = (cc > x0 + 6) & (rr < y0 - 5)
        X = (cc * 8 + 4 + self.px - self.fx[1]) / self.fx[0]
        Y = (rr * 8 + 4 + self.py - self.fy[1]) / self.fy[0]
        perp = np.abs(X - Y) / np.sqrt(2) * abs(self.fx[0]) / 8
        self.ok &= perp > 3.6
        sat = np.ptp(g, axis=2) > 90
        self.dots = []
        for red in (g[..., 1] - g[..., 2] > -20, g[..., 1] - g[..., 2] < -100):
            m = sat & red
            r, c = rr[m], cc[m]
            r0, c0 = (r.min() + r.max()) / 2, (c.min() + c.max()) / 2
            self.dots.append((c0, r0))
            self.ok &= np.hypot(cc - c0, rr - r0) > 11.5
        # misfit is judged against rounding and, at edges, the sharpness of the local step
        lo, hi = g.copy(), g.copy()
        for dr in (-1, 0, 1):
            for dc in (-1, 0, 1):
                s = np.roll(g, (dr, dc), (0, 1))
                lo, hi = np.minimum(lo, s), np.maximum(hi, s)
        self.step = hi - lo
        self.weigh(0.45, 25)

    def weigh(self, floor, cap, edge=0.08, dead=0.0):
        self.cap, self.dead = cap, dead
        self.w = 1 / np.sqrt(floor**2 + (edge * self.step)**2)
        self.w[~self.ok] = 0
        p = self.pad = 30
        self.wp = np.pad(self.w, ((p, p), (p, p), (0, 0)))

    def pos(self, x, y):
        """Picture column and row (pixel edges at whole numbers) of a value."""
        return ((np.polyval(self.fx, x) + 0.5 - self.px) / 8, (np.polyval(self.fy, y) + 0.5 - self.py) / 8)

    def isolated(self):
        """Lattice-free fits of discs that stand alone; gives radius, kernel and the lattice phase."""
        one = (np.abs(self.g - [89, 112, 120]).max(2) <= 2)
        white = self.g.min(2) > 250
        rr, cc = np.mgrid[-12:13, -12:13]
        d = np.hypot(rr, cc)
        inner, outer = d < 6.5, (d > 10.3) & (d < 11.5)
        found = []
        for r in range(12, self.nr - 12):
            for c in range(12, self.nc - 12):
                if one[r, c] and self.ok[r, c] and one[r - 12:r + 13, c - 12:c + 13][inner].all() \
                        and white[r - 12:r + 13, c - 12:c + 13][outer].all():
                    found.append((c, r))
        groups = []
        for c, r in found:
            for q in groups:
                if np.hypot(q[0][0] - c, q[0][1] - r) < 6:
                    q.append((c, r))
                    break
            else:
                groups.append([(c, r)])
        cen = [tuple(np.mean(q, axis=0) + 0.5) for q in groups]
        h = M // 2

        def residual(q):
            K = kernel(q[1], q[2])
            out = []
            for i, (c, r) in enumerate(cen):
                c0, r0 = int(c) - h, int(r) - h
                H = disc(q[3 + 2 * i] - c0, q[4 + 2 * i] - r0, q[0])
                p = np.minimum(255, 47 + 208 * (K @ H @ K.T))
                o = self.g[r0:r0 + M, c0:c0 + M, 0]
                out.append(((p - o) * (self.ok[r0:r0 + M, c0:c0 + M])).ravel())
            return np.concatenate(out)

        s = least_squares(residual, [8.23, -0.65, 1.03] + [v for c in cen for v in c], diff_step=1e-3)
        self.R, A, sc = s.x[:3]
        self.K = kernel(A, sc)
        xs = (s.x[3::2] * 8 + self.px - 0.5 - self.fx[1]) / self.fx[0]
        ys = (s.x[4::2] * 8 + self.py - 0.5 - self.fy[1]) / self.fy[0]
        self.free = np.c_[xs, ys]
        ph = []
        for v in (xs, ys):
            z = np.exp(2j * np.pi * v / STEP).mean()
            ph.append((np.angle(z) * STEP / 2 / np.pi) % STEP)
        self.phase = tuple(ph)
        dev = [np.abs((v - p + STEP / 2) % STEP - STEP / 2).max() for v, p in zip((xs, ys), ph, strict=True)]
        self.lattice_misfit = max(dev)

    # ---- the layered fit ----
    def setup(self):
        self.sites, self.win, self.T = [], [], []
        h = M // 2
        rr, cc = np.mgrid[:self.nr, :self.nc]
        for i in range(0, 45):
            for j in range(0, 25):
                x, y = self.phase[0] + STEP * i, self.phase[1] + STEP * j
                c, r = self.pos(x, y)
                inside = (np.hypot(cc + 0.5 - c, rr + 0.5 - r) < 6.6) & self.ok
                if (self.g[..., 0][inside] > 100).sum() > 6:
                    continue            # paper shows inside it (a few edge pixels may)
                near = (np.hypot(cc + 0.5 - c, rr + 0.5 - r) < 9.5) & self.ok
                if near.sum() < 6:
                    continue            # wholly behind the axes, the line or a dot
                c0, r0 = int(c) - h, int(r) - h
                self.sites.append((i, j))
                self.win.append((c0, r0))
                self.T.append(disc(c - c0, r - r0, self.R))
        self.index = {s: k for k, s in enumerate(self.sites)}
        p = self.pad
        self.H = np.ones(((self.nr + 2 * p) * SS, (self.nc + 2 * p) * SS))
        self.gp = np.pad(self.g, ((p, p), (p, p), (0, 0)), constant_values=255)
        self.n = np.zeros(len(self.sites), int)
        self.most = np.full(len(self.sites), 99)

    def _sl(self, c0, r0):
        p = self.pad
        a, b = (r0 - PAD + p) * SS, (c0 - PAD + p) * SS
        L = (M + 2 * PAD) * SS
        return (slice(a, a + L), slice(b, b + L)), (slice(r0 + p, r0 + p + M), slice(c0 + p, c0 + p + M))

    def cost(self, H, sg):
        t = self.K @ H @ self.K.T
        e = np.abs(np.minimum(255, TEAL + (255 - TEAL) * t[..., None]) - self.gp[sg])
        e = np.maximum(e - self.dead, 0) * self.wp[sg]
        return np.minimum(e * e, self.cap).sum() / 3

    def change(self, k, add):
        """Change of the misfit if one disc is added to (or taken from) site k."""
        if add and self.n[k] >= self.most[k]:
            return 1e9
        sh, sg = self._sl(*self.win[k])
        H = self.H[sh]
        return self.cost(H * self.T[k] if add else H / self.T[k], sg) - self.cost(H, sg)

    def put(self, k, add):
        sh, _ = self._sl(*self.win[k])
        if add:
            self.H[sh] *= self.T[k]
        else:
            self.H[sh] /= self.T[k]
        self.n[k] += 1 if add else -1

    def near(self, k, reach=1):
        i, j = self.sites[k]
        return [self.index[(i + a, j + b)] for a in range(-reach, reach + 1) for b in range(-reach, reach + 1)
                if (a or b) and (i + a, j + b) in self.index]

    def solve(self, rng=None):
        """Coarse to fine: first the plain shapes, then the last grey levels of the core."""
        for stage in ((6, 1e9), (2, 400), (0.45, 25), (0.3, 25, 0.04, 0.5)):   # last: rounding allowed for
            self.weigh(*stage)
            self.descend(rng)

    def descend(self, rng, only=None):
        N = len(self.sites)
        among = range(N) if only is None else only
        d = np.full(N, 1e9)
        d[list(among)] = [self.change(k, True) for k in among]
        while True:                                                 # add the disc that helps most
            v = d if rng is None else d * rng.uniform(0.6, 1.0, N)
            k = int(np.argmin(v))
            if d[k] > -PENALTY:
                break
            self.put(k, True)
            for q in [k, *self.near(k, 4)] if only is None else among:
                d[q] = self.change(q, True)
        for _ in range(12):                                         # then remove, move, add
            changed = False
            order = among if rng is None else rng.permutation(N)
            for k in order:
                if self.n[k]:
                    away = self.change(k, False)
                    self.put(k, False)
                    best, to = away - PENALTY, ()
                    one = sorted((away + self.change(q, True), q) for q in self.near(k, 2))
                    if one and one[0][0] < best - 1e-6:
                        best, to = one[0][0], (one[0][1],)
                    for v, q in one[:6]:                            # one disc replaced by two
                        self.put(q, True)
                        for u in [q, *self.near(q, 2)]:
                            v2 = v + self.change(u, True) + PENALTY
                            if v2 < best - 1e-6:
                                best, to = v2, (q, u)
                        self.put(q, False)
                    if best < -1e-3:
                        changed = True
                        for q in to:
                            self.put(q, True)
                    else:
                        self.put(k, True)
                if self.change(k, True) < -PENALTY:
                    self.put(k, True)
                    changed = True
            if not changed:
                break

    def total(self):
        s = 0.0
        p = self.pad
        for r0 in range(-PAD, self.nr, M):
            for c0 in range(-PAD, self.nc, M):
                if r0 + p + M <= self.gp.shape[0] - PAD and c0 + p + M <= self.gp.shape[1] - PAD:
                    sh, sg = self._sl(c0, r0)
                    s += self.cost(self.H[sh], sg)
        return s

    def support(self, k):
        """How much worse the picture is redrawn with one disc fewer at site k, the rest rearranged."""
        away = self.change(k, False)
        self.put(k, False)
        best = min([away] + [away + self.change(q, True) for q in self.near(k)])
        self.put(k, True)
        if best < NEEDED or best > CLEAR:
            return best
        n, H = self.n.copy(), self.H.copy()
        before = self.total() + PENALTY * n.sum()
        self.most[k] = n[k] - 1
        self.put(k, False)
        self.descend(None, sorted([k, *self.near(k, 4)]))
        rise = self.total() + PENALTY * self.n.sum() - before
        self.n, self.H = n, H
        self.most[k] = 99
        return min(best, rise)

    def required(self, k):
        """(how many discs at site k the picture requires, the support of the last of them)."""
        n, H = self.n.copy(), self.H.copy()
        m, s = n[k], 0.0
        while m:
            s = self.support(k)
            if s >= NEEDED:
                break
            m -= 1
            if m:
                # fewer fit as well: ask the same of the arrangement with one fewer here
                self.most[k] = m
                self.put(k, False)
                self.descend(None, sorted([k, *self.near(k, 4)]))
                self.most[k] = 99
                m = min(m, self.n[k])
        self.n, self.H = n, H
        return int(m), float(s)


def read(image, at):
    f = Fit(np.asarray(image)[..., :3])
    f.isolated()
    f.setup()
    f.solve()
    # half-width: the calibration, the scatter of the free fits about the lattice, and half a picture
    # pixel for how well the embedded picture is placed against the axes drawn over it
    half = 2 * np.sqrt(f.misfit**2 + f.lattice_misfit**2 + (0.5 * 8 / abs(f.fx[0]))**2)
    out = []
    for k in np.nonzero(f.n)[0]:
        m, s = f.required(k)
        i, j = f.sites[k]
        x, y = f.phase[0] + STEP * i, f.phase[1] + STEP * j
        col, row = np.polyval(f.fx, x), np.polyval(f.fy, y)
        note = f"misfit rises by {s:.0f} without it"
        if m > 1:
            note += f"; one of {m} coincident discs, counted from the darkness"
        for _ in range(m):
            out.append({"x": float(x), "y": float(y), "lo": float(y - half), "hi": float(y + half),
                        "px": [float(col), float(row)], "note": note})
    return out
