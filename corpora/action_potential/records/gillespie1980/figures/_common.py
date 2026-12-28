"""Shared code of the figure readings of gillespie1980 (all figures are 600-dpi bilevel line drawings).

Positions in _panels.py are seeds only, in 'd' units (page pixels at 1200 dpi / 5.0427); everything read
comes from the image:
- axis lines: dark runs near the seeded line, row by row (column by column), and a straight line through them;
- ticks: strokes leaving the line on the seeded side; the one nearest each seeded label position is taken;
- calibration: least squares of label (or its log10) against tick position; the misfit is the largest residual.
  A slightly rotated panel is allowed for: a point is carried to each axis parallel to the other axis;
- markers: open, filled or half-filled circles are found with a ring or disc template, or seeded where they
  overlap, and all circles of a cluster are then moved together until the drawn union of circles agrees
  with the ink best (fewest differing pixels);
- traces: a straight line fitted to the ink within a short time window, inside a band about a guide.
"""
import numpy as np
from scipy import ndimage as ndi
from scipy.signal import fftconvolve

F = 5.0427


def dark(image):
    g = image.astype(float)
    if g.ndim == 3:
        g = g[..., :3].mean(axis=2)
    return g < 128


def _groups(idx, gap=2):
    out = []
    for i in idx:
        if out and i - out[-1][-1] <= gap:
            out[-1].append(i)
        else:
            out.append([i])
    return out


def _line(d, along0, along1, pos, band):
    """Centre of the axis line as a function of the coordinate along it; d is oriented [along, across]."""
    a, p = [], []
    lo = max(0, int(pos - band))
    for i in range(max(0, int(along0)), min(d.shape[0], int(along1))):
        for g in _groups(np.nonzero(d[i, lo:int(pos + band)])[0], 1):
            if 5 <= len(g) <= 24:
                a.append(i)
                p.append(lo + (g[0] + g[-1]) / 2.0)
    a, p = np.array(a, float), np.array(p, float)
    # start from the commonest position, allow for a tilt, and drop what is not the line
    k = np.abs(p - np.median(p)) < band
    for tol in (12, 6, 4, 3):
        s, b = np.polyfit(a[k], p[k], 1)
        k = np.abs(p - (s * a + b)) < tol
    return float(s), float(b)


def _ticks(d, s, b, seeds, side):
    """Positions along the line (d oriented [along, across]) of the ticks nearest the seeds."""
    out = []
    for seed in seeds:
        rows = []
        for i in range(max(0, int(seed - 40)), min(d.shape[0], int(seed + 40))):
            c = s * i + b
            q = [int(round(c + side * k)) for k in range(12, 34)]
            if min(q) >= 0 and max(q) < d.shape[1] and d[i, q].mean() > 0.95:
                rows.append(i)
        gs = [g for g in _groups(rows) if 4 <= len(g) <= 30]
        if not gs:
            raise ValueError("no tick near %.0f" % seed)
        out.append(min((float(np.mean(g)) for g in gs), key=lambda t: abs(t - seed)))
    return out


def _fit(px, labels, log):
    v = np.log10(labels) if log else np.asarray(labels, float)
    a, b = np.polyfit(px, v, 1)
    res = (np.polyval([a, b], px) - v) / a
    return a, b, float(np.max(np.abs(res)))


class Cal:
    """The calibration of a panel from its config P (see _panels.py)."""

    def __init__(self, d, P):
        x0, y0 = P["crop"][0], P["crop"][1]
        self.o = (x0, y0)
        O = P["y"]
        rows = [(p - y0) * F for _, p in O["ticks"]]
        self.sy, by = _line(d, min(rows), max(rows), (O["line"] - x0) * F, O.get("band", 7) * F)
        self.cy = lambda r: self.sy * r + by
        self.yt = _ticks(d, self.sy, by, rows, O.get("side", 1))
        self.log = O.get("log", False)
        ay, by_, self.my = _fit(np.array(self.yt), [v for v, _ in O["ticks"]], self.log)
        if len(rows) == 2:
            self.my = 3.0  # two ticks show no misfit: the largest found on the other panels
        self._y = (ay, by_)
        self.tail = None
        self.xt = []
        if "x" not in P:
            self.sx, self.rx = 0.0, (lambda c: 0.0)
            return
        A = P["x"]
        cols = [(p - x0) * F for _, p in A["ticks"]]
        self.sx, bx = _line(d.T, min(cols), max(cols), (A["line"] - y0) * F, A.get("band", 7) * F)
        self.rx = lambda c: self.sx * c + bx
        self.xt = _ticks(d.T, self.sx, bx, cols, A.get("side", -1))
        ax, bx_, self.mx = _fit(np.array(self.xt), [v for v, _ in A["ticks"]], False)
        if len(cols) == 2:
            self.mx = 3.0
        self._x = (ax, bx_)
        if "tail" in A:
            v, p = A["tail"]
            self.tail = (v, _ticks(d.T, self.sx, bx, [(p - x0) * F], A.get("side", -1))[0])

    def y(self, c, r):
        v = self._y[0] * (r - self.sx * (c - self.cy(r))) + self._y[1]
        return float(10 ** v if self.log else v)

    def cp(self, c, r):
        return c - self.sy * (r - self.rx(c)) if self.xt else c

    def x(self, c, r):
        cp = self.cp(c, r)
        if self.tail and abs(cp - self.tail[1]) < 25:
            return float(self.tail[0])
        return float(self._x[0] * cp + self._x[1])

    def col(self, x, r):
        cp = (x - self._x[1]) / self._x[0]
        return cp + self.sy * (r - self.rx(cp))

    def report(self):
        return "ordinate ticks at rows %s, misfit %.1f px; abscissa ticks at columns %s, misfit %.1f px" % (
            [round(t) for t in self.yt], self.my, [round(t) for t in self.xt], self.mx if self.xt else 0)


# ------------------------------------------------------------------ markers
def _shape(kind, yy, xx, ro, ri):
    q = np.hypot(yy, xx)
    m = q <= ro
    if kind == "open":
        m &= q >= ri
    elif kind == "half":  # left half open, right half filled
        m &= (q >= ri) | (xx >= 0)
    return m


def _detect(d, kind, ro, ri, thr):
    R = int(ro + 6)
    yy, xx = np.mgrid[-R:R + 1, -R:R + 1].astype(float)
    q = np.hypot(yy, xx)
    on = _shape(kind, yy, xx, ro - 2, ri + 2)
    if kind == "open":
        off = q <= ri - 3
    elif kind == "half":
        off = (q <= ri - 3) & (xx < -3)
    else:
        off = (q > ro + 2) & (q <= ro + 5)
    f = d.astype(float)
    a = fftconvolve(f, (on / on.sum())[::-1, ::-1], "same")
    s = a - (1.0 if kind != "filled" else 0.5) * fftconvolve(f, (off / off.sum())[::-1, ::-1], "same")
    if kind != "open":
        s[a < 0.92] = -1  # a solid part must be solid
    pk = np.argwhere((s >= ndi.maximum_filter(s, size=int(0.6 * ro)) - 1e-9) & (s > thr))
    out = []
    for r, c in sorted(pk.tolist(), key=lambda p: (-round(float(s[p[0], p[1]]), 6), p)):
        if all(np.hypot(c - o[0], r - o[1]) > 0.5 * ro for o in out):  # one marker per place
            out.append((float(c), float(r)))
    return out


def _radii(d, ms, ro, ri):
    """Outer and inner radius of the drawn circles: the pair that fits the clean, isolated ones best."""
    iso = [m for m in ms if all(o is m or np.hypot(m["c"] - o["c"], m["r"] - o["r"]) > 2.3 * ro for o in ms)][:6]
    if len(iso) < 2:
        return ro, ri
    best = None
    for o in range(ro - 4, ro + 5):
        for i in (range(max(1, ri - 4), ri + 5) if ri else (0,)):
            e = 0
            for m in iso:
                r0, c0, k = int(m["r"]) - o - 6, int(m["c"]) - o - 6, 2 * o + 13
                im = d[max(0, r0):r0 + k, max(0, c0):c0 + k]
                yy, xx = np.mgrid[max(0, r0):max(0, r0) + im.shape[0], max(0, c0):max(0, c0) + im.shape[1]].astype(float)
                yy, xx = yy - m["r"], xx - m["c"]
                e += int(((_shape(m["kind"], yy, xx, o, i) != im) & (np.hypot(yy, xx) <= ro + 5)).sum())
            if best is None or e < best[0]:
                best = (e, o, i)
    return best[1], best[2]


def _refine(d, ms, ro, ri):
    """Move the circles of each cluster together to the least difference between drawn and found ink."""
    n = len(ms)
    lab = list(range(n))
    for i in range(n):
        for j in range(i):
            if np.hypot(ms[i]["c"] - ms[j]["c"], ms[i]["r"] - ms[j]["r"]) < 2 * ro + 6:
                a, b = lab[i], lab[j]
                lab = [b if q == a else q for q in lab]
    for g in sorted(set(lab)):
        G = [m for m, q in zip(ms, lab) if q == g]
        pad = ro + 10
        r0 = int(max(0, min(m["r"] for m in G) - pad))
        r1 = int(min(d.shape[0], max(m["r"] for m in G) + pad))
        c0 = int(max(0, min(m["c"] for m in G) - pad))
        c1 = int(min(d.shape[1], max(m["c"] for m in G) + pad))
        im = d[r0:r1, c0:c1]
        yy, xx = np.mgrid[r0:r1, c0:c1].astype(float)
        near = np.zeros(im.shape, bool)
        for m in G:
            near |= np.hypot(yy - m["r"], xx - m["c"]) <= ro + 8
        masks = [_shape(m["kind"], yy - m["r"], xx - m["c"], ro, ri) for m in G]

        def cost(ks):
            return int(((np.logical_or.reduce(ks) != im) & near).sum())
        best = cost(masks)
        for step in (4.0, 2.0, 1.0, 0.5):
            for _ in range(25):
                moved = False
                for i, m in enumerate(G):
                    for dc, dr in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1)):
                        k = _shape(m["kind"], yy - m["r"] - dr * step, xx - m["c"] - dc * step, ro, ri)
                        q = cost(masks[:i] + [k] + masks[i + 1:])
                        if q < best:
                            best, moved = q, True
                            masks[i] = k
                            m["c"] += dc * step
                            m["r"] += dr * step
                            break
                if not moved:
                    break
        for m in G:
            others = [np.hypot(m["c"] - o["c"], m["r"] - o["r"]) for o in G if o is not m]
            m["near"] = min(others) if others else 1e9
            m["misfit"] = best / (len(G) * np.pi * ro * ro)
    return ms


def _in(b, c, r):
    return b[0] <= c <= b[2] and b[1] <= r <= b[3]


def find(d, P):
    """All markers of the panel: detected in `box` outside `skip`, or seeded inside the `hand` boxes."""
    x0, y0 = P["crop"][:2]
    px = lambda b: [(b[0] - x0) * F, (b[1] - y0) * F, (b[2] - x0) * F, (b[3] - y0) * F]
    M = P["markers"]
    ro, ri = M["ro"], M["ri"]
    ms = []
    for kind in M["kinds"]:
        for c, r in _detect(d, kind, ro, ri, (0.75 if kind == "open" else 0.6)):
            if _in(px(M["box"]), c, r) and not any(_in(px(b), c, r) for b in M.get("skip", []) + M.get("hand", [])):
                ms.append({"c": c, "r": r, "kind": kind})
    ms.sort(key=lambda m: (m["c"], m["r"]))
    for k in (1, 2):  # centre on the first radii, measure them, centre again
        ms = _refine(d, ms, ro, ri)
        ro, ri = _radii(d, ms, ro, ri)
    for kind, c, r in M.get("seeds", []):
        ms.append({"c": (c - x0) * F, "r": (r - y0) * F, "kind": kind})
    return _refine(d, ms, ro, ri)


def _slopes(ms):
    """|dr/dc| of the points about each point: a line through it and its nearest neighbours in column."""
    out = []
    for m in ms:
        nb = sorted(ms, key=lambda o: abs(o["c"] - m["c"]))[:5]
        c, r = np.array([o["c"] for o in nb]), np.array([o["r"] for o in nb])
        out.append(min(4.0, abs(np.polyfit(c, r, 1)[0])) if np.ptp(c) > 20 else 0.0)
    return out


def markers(image, P, kind=None, keep=None):
    d = dark(image)
    cal = Cal(d, P)
    ms = [m for m in find(d, P) if kind is None or m["kind"] == kind]
    if keep is not None:
        ms = [m for m in ms if keep(m["c"] / F + P["crop"][0], m["r"] / F + P["crop"][1])]
    ms.sort(key=lambda m: (m["c"], m["r"]))
    ro = P["markers"]["ro"]
    out = []
    for m, s in zip(ms, _slopes(ms)):
        cen = 3.0 if m["near"] > 1.4 * ro else (5.0 if m["near"] > 0.8 * ro else 8.0)
        h = float(np.hypot(cen + cal.my, s * (cen + cal.mx)))
        c, r = m["c"], m["r"]
        out.append(point(cal, cal.x(c, r), c, r, h, "%s circle%s; interval %.0f px: centring %.0f, ordinate misfit %.1f, "
                         "abscissa misfit %.1f px times the local slope %.1f" % (
                             m["kind"], "" if cen == 3 else " overlapping another", h, cen, cal.my, cal.mx, s)))
    return out


def point(cal, x, c, r, h, note):
    ys = sorted((cal.y(c, r - h), cal.y(c, r + h)))
    return {"x": float(x), "y": cal.y(c, r), "lo": ys[0], "hi": ys[1], "px": [float(c), float(r)],
            "px_lo": float(r + h), "px_hi": float(r - h), "note": note}


# ------------------------------------------------------------------ traces
def _local(d, c, w, lo, hi):
    """Ink in columns c +- w between rows lo(c) and hi(c): row at c of a line through it, slope, standard error."""
    a, b = int(max(0, c - w)), int(min(d.shape[1], c + w + 1))
    sub = d[:, a:b].copy()
    for j in range(b - a):
        l, h = int(max(0, lo(a + j))), int(min(d.shape[0], hi(a + j)))
        sub[:l, j] = False
        sub[h:, j] = False
    lab, n = ndi.label(sub, np.ones((3, 3)))
    if n == 0:
        return None
    rr, cc = np.nonzero(sub)
    cc = cc + a - c
    if np.ptp(cc) > 0.8 * w and rr.size > 20:
        s, r = np.polyfit(cc, rr, 1)
        for _ in range(3):  # drop ink far from the line (specks, an adjoining branch)
            e = rr - (s * cc + r)
            k = np.abs(e) <= max(8.0, 3.0 * np.std(e))
            if k.sum() < 20 or np.ptp(cc[k]) < 0.6 * w:
                break
            s, r = np.polyfit(cc[k], rr[k], 1)
        sd = float(np.std(rr[k] - (s * cc[k] + r)))
    else:
        s, r, sd = 0.0, float(rr.mean()), float(rr.std())
    return float(r), float(s), sd, n


def trace(image, at, P, T):
    """Row of a trace at each time. T: guide [(d column, d row), ...] and half-height `h` (d), or rows
    `rows` (d) for a trace that is alone; `w` half-window in x units; `dots` if drawn as separate dots."""
    d = dark(image)
    cal = Cal(d, P)
    x0, y0 = P["crop"][:2]
    if "guide" in T:
        gc = np.array([(p[0] - x0) * F for p in T["guide"]])
        gr = np.array([(p[1] - y0) * F for p in T["guide"]])
        h = T["h"] * F
        lo, hi = (lambda c: np.interp(c, gc, gr) - h), (lambda c: np.interp(c, gc, gr) + h)
    else:
        a, b = ((v - y0) * F for v in T["rows"])
        lo, hi = (lambda c: a), (lambda c: b)
    out = []
    for x in at:
        r = (lo(cal.col(x, 0)) + hi(cal.col(x, 0))) / 2
        q = None
        for _ in range(3):
            c = cal.col(x, r)
            q = _local(d, c, T["w"] / abs(cal._x[0]), lo, hi)
            if q is None:
                break
            r = q[0]
        if q is None:
            out.append({"x": float(x), "y": None, "note": "no ink of the trace at this time"})
            continue
        r, s, sd, n = q
        cen = 2 * sd / np.sqrt(max(1, n - 2)) + 1.5 if T.get("dots") else 3.0
        half = float(np.hypot(cen + cal.my, s * (2.0 + cal.mx)))
        out.append(point(cal, x, c, r, half, "%s; interval %.0f px: position %.1f, ordinate misfit %.1f, abscissa misfit %.1f px "
                         "times slope %.1f" % ("line through %d dots" % n if T.get("dots") else "centre of the stroke",
                                               half, cen, cal.my, cal.mx, abs(s))))
    return out


def lone_record(image, at, P, T):
    """A record drawn without a time bar, whose legend states how much of the test pulse it shows (T: length,
    boxes in d): zero is its highest dot, the capacity transient at the start of the pulse, and the last dot
    is at `length`."""
    d = dark(image)
    cal = Cal(d, P)
    x0, y0 = P["crop"][:2]
    sub = np.zeros_like(d)
    b = [0, d.shape[0], 0, 0]
    for q in T["boxes"]:  # neighbouring records overlap in time, not in level
        b = [int((q[0] - x0) * F), int((q[1] - y0) * F), int((q[2] - x0) * F), int((q[3] - y0) * F)]
        sub[b[1]:b[3], b[0]:b[2]] = d[b[1]:b[3], b[0]:b[2]]
    lab, n = ndi.label(sub, np.ones((3, 3)))
    size = ndi.sum(sub, lab, range(1, n + 1))
    cs = [(q[0], q[1]) for q, z in zip(ndi.center_of_mass(sub, lab, range(1, n + 1)), size) if z >= 20]
    c0, c1 = min(cs)[1], max(q[1] for q in cs)
    t0, t1 = 0.0, T["length"]
    k = (c1 - c0) / t1
    dx = 0.06 * k  # the start is known to about 0.06 msec
    out = []
    for x in at:
        c = c0 + (x - t0) * k
        q = _local(sub, c, T["w"] * k, lambda c: 0, lambda c: d.shape[0])
        if q is None:
            out.append({"x": float(x), "y": None, "note": "no dots at this time"})
            continue
        r, s, sd, n = q
        cen = 2 * sd / np.sqrt(max(1, n - 2)) + 1.5
        h = float(np.hypot(cen + cal.my, s * dx))
        out.append(point(cal, x, c, r, h, "line through %d dots; interval %.0f px: position %.1f, ordinate misfit %.1f, "
                         "0.06 msec of time times the slope" % (n, h, cen, cal.my)))
    return out


def peaks(image, P, recs):
    """Peak of each small record: the lowest point of a parabola through the ink about it.
    recs: (x label, d box about the peak)."""
    d = dark(image)
    cal = Cal(d, P)
    x0, y0 = P["crop"][:2]
    out = []
    for x, b in recs:
        c0, r0, c1, r1 = (int(v) for v in ((b[0] - x0) * F, (b[1] - y0) * F, (b[2] - x0) * F, (b[3] - y0) * F))
        rr, cc = np.nonzero(d[r0:r1, c0:c1])
        m = (c1 - c0) / 2.0
        k = np.ones(rr.size, bool)
        for _ in range(4):
            q = np.polyfit(cc[k] - m, rr[k], 2)
            e = rr - np.polyval(q, cc - m)
            k = np.abs(e) < 2.5 * np.std(e[k])
        grid = np.linspace(cc.min(), cc.max(), 200) - m
        v = np.polyval(q, grid)
        i = int(np.argmax(v))
        sd = float(np.std(e[k]))
        half = 0.4 * sd + 2.0 + cal.my
        out.append(point(cal, x, c0 + m + grid[i], r0 + v[i], half, "lowest point of a parabola through the dots about the peak; "
                         "scatter of the ink %.0f px, interval %.0f px" % (sd, half)))
    return out
