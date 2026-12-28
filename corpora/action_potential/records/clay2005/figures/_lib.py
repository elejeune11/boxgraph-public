"""Shared reading code for the figures of this record. Every position is found in the rendered image; the only
numbers taken from the paper are the printed axis labels and calibration-bar lengths the callers match to it.

Approximate positions (where to look for a tick, a bar or a panel) are given by the callers in pixels of the
crop; the tick, bar or curve itself is then located from the ink, and the straight-line fit of the ticks to
their labels gives the calibration and its misfit."""
import numpy as np
from scipy import ndimage


def ink(image, thr=128):
    return image[..., :3].astype(int).max(axis=2) < thr


def runs(idx, gap=1):
    out = []
    for i in idx:
        if out and i - out[-1][1] <= gap:
            out[-1][1] = int(i)
        else:
            out.append([int(i), int(i)])
    return out


def tick_col(m, c, r0, r1, w=30):
    """Centre column of the vertical tick near column c, from the ink of rows r0..r1."""
    c, r0, r1 = int(c), int(r0), int(r1)
    f = m[r0:r1, c - w:c + w].mean(axis=0)
    g = [r for r in runs(np.nonzero(f > 0.6)[0]) if r[1] - r[0] < 25]
    if not g:
        raise ValueError(f"no tick near column {c}")
    b = min(g, key=lambda r: abs((r[0] + r[1]) / 2 - w))
    return c - w + (b[0] + b[1]) / 2


def tick_row(m, r, c0, c1, w=30):
    r, c0, c1 = int(r), int(c0), int(c1)
    f = m[r - w:r + w, c0:c1].mean(axis=1)
    g = [q for q in runs(np.nonzero(f > 0.6)[0]) if q[1] - q[0] < 25]
    if not g:
        raise ValueError(f"no tick near row {r}")
    b = min(g, key=lambda q: abs((q[0] + q[1]) / 2 - w))
    return r - w + (b[0] + b[1]) / 2


class Axis:
    def __init__(self, px, val):
        self.k, self.b = np.polyfit(np.array(px, float), np.array(val, float), 1)
        self.mis = float(np.max(np.abs((np.array(val) - self.b) / self.k - np.array(px)))) if len(px) > 2 else 1.0
        self.mis = max(self.mis, 0.5)
        self.slope, self.c0 = 0.0, 0.0      # tilt of a scanned axis: rows per column, zero at column c0

    def tilt(self, m, a, b, c0):
        """Take the tilt from the x axis line, found near (column, row) a and b."""
        ra, rb = (tick_row(m, r, c - 12, c + 13, w=16) for c, r in (a, b))
        self.slope, self.c0 = (rb - ra) / (b[0] - a[0]), c0
        return self

    def at(self, row, col):
        return self.val(row - self.slope * (col - self.c0))

    def val(self, px):
        return float(self.k * px + self.b)

    def px(self, v):
        return float((v - self.b) / self.k)


def axes(m, xt, yt, xrows, ycols, w=30):
    """xt, yt: [(approximate pixel, printed label), ...]; xrows, ycols: where the tick stubs' ink is."""
    x = Axis([tick_col(m, c, *xrows, w=w) for c, _ in xt], [v for _, v in xt])
    y = Axis([tick_row(m, r, *ycols, w=w) for r, _ in yt], [v for _, v in yt])
    return x, y


def disc(r):
    y, x = np.ogrid[-r:r + 1, -r:r + 1]
    return x * x + y * y <= r * r


def blobs(m, r_open, box=None, min_area=1):
    """Solid marks: what is left of the ink after an opening with a disc of radius r_open (thin lines, bars and
    text strokes vanish). Returns [(col, row, width, height, area)] sorted by column, and the opened mask."""
    c0, r0, c1, r1 = map(int, box) if box is not None else (0, 0, m.shape[1], m.shape[0])
    mm = np.pad(m[r0:r1, c0:c1], 1)
    er = ndimage.distance_transform_edt(mm) > r_open
    if not er.any():
        return [], np.zeros_like(m)
    op = (ndimage.distance_transform_edt(~er) <= r_open)[1:-1, 1:-1]
    full = np.zeros_like(m)
    full[r0:r0 + op.shape[0], c0:c0 + op.shape[1]] = op
    lab, n = ndimage.label(op)
    out = []
    for i, s in enumerate(ndimage.find_objects(lab), 1):
        a = int((lab[s] == i).sum())
        if a < min_area:
            continue
        cy, cx = ndimage.center_of_mass(lab[s] == i)
        out.append((c0 + s[1].start + cx, r0 + s[0].start + cy, s[1].stop - s[1].start, s[0].stop - s[0].start, a))
    return sorted(out), full


def stem(m, col, row, step, half=2, gap=6):
    """Last row of the vertical line through (col, row) in direction step."""
    c, r, last, miss = int(round(col)), int(round(row)), int(round(row)), 0
    while 0 <= r < m.shape[0]:
        if m[r, c - half:c + half + 1].any():
            last, miss = r, 0
        else:
            miss += 1
            if miss > gap:
                break
        r += step
    return last


def point(x, y, xa, ya, e_px, **kw):
    v = ya.at(y, x)
    e = (e_px + ya.mis) * abs(ya.k)
    return {"x": kw.pop("x_as") if "x_as" in kw else xa.val(x), "y": v, "lo": v - e, "hi": v + e, "px": [float(x), float(y)],
            "px_lo": float(y - e_px), "px_hi": float(y + e_px), **kw}


def with_bar(p, m, x, y, half_mark, ya, clean=None):
    """Add the error bar through a mark centred at (x, y): its ends in the ink, at least the mark itself."""
    up, dn = stem(m, x, y, -1), stem(m, x, y, +1)
    hid = up > y - half_mark - 6 and dn < y + half_mark + 6
    e = 2 + ya.mis
    a, b = ya.val(dn), ya.val(up)
    p.update(bar_lo=min(a, b), bar_hi=max(a, b), bar_lo_outer=min(a, b) - e * abs(ya.k),
             bar_hi_outer=max(a, b) + e * abs(ya.k))
    if hid:
        p["note"] = "error bar hidden inside the marker: at most the marker"
    return p


def component(m, seed, box=None):
    """The connected ink that touches the box around seed (col, row, half-width): the largest such piece."""
    c0, r0, c1, r1 = map(int, box) if box is not None else (0, 0, m.shape[1], m.shape[0])
    lab, _ = ndimage.label(m[r0:r1, c0:c1], structure=np.ones((3, 3)))
    c, r, w = map(int, seed)
    c, r = c - c0, r - r0
    ids = np.unique(lab[max(0, r - w):r + w, max(0, c - w):c + w])
    ids = ids[ids > 0]
    if not len(ids):
        raise ValueError(f"no ink near {seed}")
    n = np.bincount(lab.ravel())
    full = np.zeros_like(m)
    full[r0:r1, c0:c1] = lab == max(ids, key=lambda i: int(n[i]))
    return full


def vbar(m, c, r0, r1, w=40):
    """Top and bottom row of the vertical calibration bar near column c, between rows r0 and r1."""
    c, r0, r1 = int(c), int(r0), int(r1)
    s = m[r0:r1, c - w:c + w]
    k = int(s.sum(axis=0).argmax())
    rr = np.nonzero(s[:, max(0, k - 6):k + 7].any(axis=1))[0]
    g = max(runs(rr, gap=6), key=lambda q: q[1] - q[0])
    return r0 + g[0], r0 + g[1]


def hbar(m, r, c0, c1, w=40):
    r, c0, c1 = int(r), int(c0), int(c1)
    s = m[r - w:r + w, c0:c1]
    k = int(s.sum(axis=1).argmax())
    cc = np.nonzero(s[max(0, k - 6):k + 7].any(axis=0))[0]
    g = max(runs(cc, gap=12), key=lambda q: q[1] - q[0])
    return c0 + g[0], c0 + g[1]


def curve_at(m, xa, ya, at, rows, near=None, extra=1.5, pick="only", max_run=60, dc=6):
    """Centre of the curve's ink run in the column of each x. rows: (r0, r1) searched. near: x -> expected y value
    (only used to choose between runs, never as the reading). The interval holds half the run, the calibration
    misfit, and the curve's own slope times the x misfit."""
    out = []
    r0, r1 = map(int, rows)

    def find(c, guess):
        g = [q for q in runs(np.nonzero(m[r0:r1, c])[0], gap=2) if q[1] - q[0] < max_run]
        if not g:
            return None
        g = [(r0 + (a + b) / 2, (b - a + 1) / 2) for a, b in g]
        if guess is not None:
            return min(g, key=lambda q: abs(q[0] - guess))
        return g[0] if pick == "top" else g[-1] if pick == "bottom" else (g[0] if len(g) == 1 else None)

    for x in at:
        c = int(round(xa.px(x)))
        guess = ya.px(near(x)) + ya.slope * (c - ya.c0) if near else None
        q = find(c, guess)
        if q is None:
            out.append({"x": x, "y": None, "note": f"no single run of ink at column {c}"})
            continue
        s = [find(c + d, q[0]) for d in (-dc, dc)]
        s = [abs(a[0] - q[0]) / dc for a in s if a is not None and abs(a[0] - q[0]) < 12 * dc]
        e = q[1] + extra + (max(s) if s else 0) * (xa.mis + 0.5)
        out.append(point(c, q[0], xa, ya, e, x_as=x))
    return out


def trace_reader(m, seed, box, tx, vy, onset=None):
    """A voltage (or current) trace of a panel. seed: a point on its resting line. tx: pixels per unit of time.
    vy: Axis of the vertical bar. Returns (columns -> (centre, half-run, top, bottom)), rest row, onset column."""
    tr = component(m, seed, box)
    cc = np.nonzero(tr.any(axis=0))[0]
    col = {}
    for c in range(cc[0], cc[-1] + 1):
        rr = np.nonzero(tr[:, c])[0]
        if len(rr):
            col[c] = ((rr[0] + rr[-1]) / 2, (rr[-1] - rr[0] + 1) / 2, rr[0], rr[-1])
    base = float(np.median([col[c][0] for c in range(cc[0] + 5, cc[0] + 45) if c in col]))
    if onset is None:
        for c in range(cc[0] + 20, cc[-1]):
            if c in col and all(c + k in col and col[c + k][0] < base - 4 for k in range(6)):
                onset = c
                break
    return col, base, onset


def trace_at(col, onset, tx, vy, at, terr):
    """Potential at times `at` after the onset. terr: relative error of the time scale."""
    out = []
    for t in at:
        c = int(round(onset + t * tx))
        if c not in col:
            out.append({"x": t, "y": None, "note": f"no ink of the trace at column {c}"})
            continue
        y, h, top, bot = col[c]
        d = 8
        s = [abs(col[c + k][0] - y) / d for k in (-d, d) if c + k in col]
        ex = 2.0 + abs(t) * tx * terr
        e = min(h, 12) + 1.5 + (max(s) if s else 0) * ex
        out.append(point(c, y, None, vy, e, x_as=t))
    return out


def peak_row(col, c0=None, c1=None):
    """The highest point (centre of the line's thickness at the tip) between two columns."""
    keys = [c for c in col if (c0 is None or c >= c0) and (c1 is None or c <= c1)]
    c = min(keys, key=lambda k: col[k][2])
    top = col[c][2]
    flat = [k for k in keys if col[k][2] <= top + 1 and abs(k - c) < 60]
    return float(np.mean(flat)), float(top)


def despeckle(m, box, n):
    """The ink of a region without its pieces of fewer than n pixels (scan specks)."""
    c0, r0, c1, r1 = map(int, box)
    lab, _ = ndimage.label(m[r0:r1, c0:c1], structure=np.ones((3, 3)))
    k = np.bincount(lab.ravel()) >= n
    k[0] = False
    out = np.zeros_like(m)
    out[r0:r1, c0:c1] = k[lab]
    return out
