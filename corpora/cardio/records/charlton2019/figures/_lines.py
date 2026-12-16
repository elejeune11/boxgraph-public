"""Shared reading code for the line panels of Figs. 2 and 7 (PDF pp. 3 and 11).

Each panel is MATLAB vector art: black ink on white, a left and a bottom spine (about 5 px at 1600
dpi), short inward tick marks on both spines, light grey grid lines (grey ~227) at the labelled
ticks, one solid line (the mean) and dashed lines (+/- 1 SD, and in Fig. 2 also +/- 2 SD). In the
simulated panels of Fig. 7 the solid line carries hollow circle markers at 25, 35, ..., 75 yr.

Calibration, all from the image:
  spines   the bottom spine is the lowest band of rows with at least 60% of the largest count of
           dark pixels (dark = grey < 128); the left spine the leftmost such band of columns (a
           constant curve can be as long as a spine, so the extreme band is taken). The plot box runs from the spines to the
           ends of the spine lines.
  ticks    short dark runs (8-60 px) standing inward from a spine, kept only where a grid line
           (grey or dark pixels over at least half the box) runs across the plot from them; the
           largest evenly spaced set of these is matched in order to the printed labels of the
           panel's spec. Where a curve lies on a tick (a dashed line on a grid row hides its tick)
           and too few ticks are found, the grid lines themselves are added as candidates: lines
           whose non-dark pixels are mostly grey (200-242) rather than white, not beside a solid
           curve. When the lowest label sits on the bottom spine (no tick of its own) the
           spec says so (y0_on_spine) and the spine is used for it. A straight-line fit gives the
           calibration; its largest misfit is reported and added to every interval.
Curves:
  ink      dark pixels inside the box, more than 6 px from the spines, tick marks removed.
  solid    the connected component of ink with the widest column extent; it is traced column by
           column from a clean stretch outward, keeping in each column the run nearest a linear
           prediction from the previous 15 columns (so dashes or markers fused to it are passed);
           runs up to the line's vertical thickness at the local slope (or 3 line widths) feed the
           prediction, and a run farther than 25 px (+3 px per column missed) is passed over.
  dashed   the other components no larger than 260 px either way (the dashes), each described by
           its column centres without the end caps (columns thinner than 75% of the dash's median
           thickness); they are chained
           left to right, each dash joined to the chain whose linear extrapolation (last 150 px)
           (or of its last 40 px, or its last centre held level) meets the dash's first column
           within 10 px + 6% of the gap, the nearest such chain winning (gaps up to 300 px, where a
           dash is fused with the solid line). Chains broken at a corner are then joined: one
           ending within 150 px before another starts, the facing centres within 15 px + 15% of
           the gap, closest pairs first. Chains covering 40% of the box are kept and
           numbered from the top; the spec names which one and how many are expected.
Values (95% intervals): in a clean column the line's centre +/- 2 px; where the run is thicker than
the line's vertical thickness at the local slope + 4 px (another line crosses), the centre is anywhere in the run at least half the line's vertical
thickness from each end, +/- 2 px; between dashes (or over a fused stretch of the solid line) the
straight line joining the nearest centres either side, +/- (3 px + 1% of the gap); beyond the first or
last ink column (at the left spine, where ink is cut) a straight-line extrapolation of the nearest
60 columns, +/- (4 px + 3% of the distance), and no value beyond 80 px. For a marker reading the centre is the midpoint of the
marker's top and bottom edges in its column, +/- 3 px. Every interval also gets the y misfit + 1 px,
and the x misfit times the local slope.
"""

import numpy as np
from scipy import ndimage


def _runs(v):
    d = np.diff(np.concatenate([[0], np.asarray(v, int), [0]]))
    return list(zip(np.flatnonzero(d == 1).tolist(), np.flatnonzero(d == -1).tolist()))


def _band(counts, last):
    """The band of long dark lines: the last (lowest row) or first (leftmost column) one, since a
    constant curve can be as long as a spine."""
    m = counts.max()
    idx = np.flatnonzero(counts > 0.6 * m)
    best = int(idx.max()) if last else int(idx.min())
    lo = hi = best
    while lo - 1 in idx:
        lo -= 1
    while hi + 1 in idx:
        hi += 1
    return lo, hi


def _groups(pos, maxlen=14):
    out, cur = [], []
    for p in sorted(pos) + [None]:
        if cur and (p is None or p != cur[-1] + 1):
            if len(cur) <= maxlen:
                out.append((cur[0] + cur[-1]) / 2.0)
            cur = []
        if p is not None:
            cur.append(p)
    return out


def _even(cands, tol=4.0):
    """The largest evenly spaced subset of candidate positions."""
    cands = sorted(cands)
    best = []
    n = len(cands)
    for i in range(n):
        for j in range(i + 1, n):
            step = cands[j] - cands[i]
            if step < 40:
                continue
            sel = [cands[i]]
            k = 1
            while True:
                want = cands[i] + k * step
                near = [c for c in cands if abs(c - want) <= tol]
                if not near:
                    break
                sel.append(min(near, key=lambda c: abs(c - want)))
                k += 1
            if len(sel) > len(best):
                best = sel
    return best


def _grid(g, dark, top, bottom, left, right, axis):
    """Grid lines (axis=1: rows, axis=0: columns) seen in the gaps between curve ink: a line whose
    non-dark pixels are mostly grey (200-242), not white, with at least 20% of it not dark, and not
    beside a solid curve (no line within 5 px more than 90% dark)."""
    sub = g[top + 3:bottom - 3, left + 3:right]
    dk = dark[top + 3:bottom - 3, left + 3:right]
    if axis == 0:
        sub, dk = sub.T, dk.T
    off = left + 3 if axis == 0 else top + 3
    grey = (sub >= 200) & (sub <= 242)
    nd = ~dk
    n = nd.sum(axis=1)
    frac = np.where(n > 0, (grey & nd).sum(axis=1) / np.maximum(n, 1), 0)
    dfrac = dk.mean(axis=1)
    pos = []
    for i in range(len(frac)):
        if n[i] < 0.2 * sub.shape[1] or frac[i] <= 0.6:
            continue
        if dfrac[max(0, i - 5):i + 6].max() > 0.9:
            continue
        pos.append(i)
    return [off + p for p in _groups(pos, maxlen=10)]


def _fit(pix, labels, what):
    if len(pix) != len(labels):
        raise ValueError(f"{what}: found {len(pix)} ticks at {[round(p) for p in pix]}, expected {len(labels)} for {labels}")
    p, v = np.array(pix, float), np.array(labels, float)
    b, a = np.polyfit(p, v, 1)
    mis = float(np.max(np.abs((v - a) / b - p)))
    return float(a), float(b), mis


def calibrate(image, spec):
    g = image[..., :3].astype(float).mean(axis=2)
    dark = g < 128
    greyish = (g >= 180) & (g < 245)
    H, W = dark.shape
    r0, r1 = _band(dark.sum(axis=1), True)
    c0, c1 = _band(dark.sum(axis=0), False)
    bottom, left = r0, c1 + 1
    row = dark[(r0 + r1) // 2]
    right = max(b for a, b in _runs(row) if a <= left + 2)
    col = dark[:, (c0 + c1) // 2]
    top = min(a for a, b in _runs(col) if b >= bottom - 2)
    lines = dark | greyish

    # x ticks: runs upward from the bottom spine
    xc = []
    for c in range(left + 3, right):
        n = 0
        while n < 80 and dark[bottom - 1 - n, c]:
            n += 1
        if 8 <= n <= 60:
            xc.append(c)
    xt = [x for x in _groups(xc) if max(lines[top:bottom - 70, int(x) + d].mean() for d in (-2, -1, 0, 1, 2)) > 0.5]
    yc = []
    for r in range(top, bottom - 3):
        n = 0
        while n < 80 and dark[r, left + n]:
            n += 1
        if 8 <= n <= 60:
            yc.append(r)
    yt = [y for y in _groups(yc) if max(lines[int(y) + d, left + 70:right].mean() for d in (-2, -1, 0, 1, 2)) > 0.5]
    xt, yt = _even(xt), _even(yt)
    nx, ny = len(spec["x"]) - (1 if spec.get("x0_on_spine") else 0), len(spec["y"]) - (1 if spec.get("y0_on_spine") else 0)
    if len(xt) != nx:
        xt = _even(sorted(set(xt) | set(_grid(g, dark, top, bottom, left, right, axis=0))))
    if len(yt) != ny:
        yt = _even(sorted(set(yt) | set(_grid(g, dark, top, bottom, left, right, axis=1))))
    if spec.get("x0_on_spine"):
        xt = [left - 0.5] + xt
    if spec.get("y0_on_spine"):
        yt = yt + [bottom - 0.5]
    xa, xb, xm = _fit(xt, spec["x"], "x axis")
    ylab = sorted(spec["y"], reverse=True)  # rows grow downward
    ya, yb, ym = _fit(sorted(yt), ylab, "y axis")
    return {"g": g, "dark": dark, "box": (top, bottom, left, right), "x": (xa, xb, xm), "y": (ya, yb, ym),
            "xt": xt, "yt": yt}


def ink(cal):
    dark = cal["dark"]
    top, bottom, left, right = cal["box"]
    m = np.zeros_like(dark)
    m[top:bottom - 6, left + 6:right] = True
    k = dark & m
    for x in cal["xt"]:
        k[bottom - 65:bottom, int(x) - 6:int(x) + 7] = False
    for y in cal["yt"]:
        k[int(y) - 6:int(y) + 7, left:left + 65] = False
    return k


def components(k):
    lab, n = ndimage.label(k, structure=np.ones((3, 3)))
    sl = ndimage.find_objects(lab)
    return lab, sl


def _predict(hist, c, n=15):
    pts = hist[-n:]
    if len(pts) < 3:
        return pts[-1][1]
    cc = np.array([p[0] for p in pts], float)
    yy = np.array([p[1] for p in pts], float)
    k, m = np.polyfit(cc, yy, 1)
    return k * c + m


def trace_solid(mask, max_jump=25.0):
    """Column -> (run, clean) along the solid line within its component mask."""
    cols = np.flatnonzero(mask.any(axis=0))
    c_lo, c_hi = int(cols.min()), int(cols.max())
    single = {}
    for c in range(c_lo, c_hi + 1):
        rs = _runs(mask[:, c])
        if len(rs) == 1:
            single[c] = rs[0]
    lens = [b - a for a, b in single.values()]
    lw = float(np.median(lens))
    clean = [c for c, (a, b) in single.items() if b - a <= lw + 3]
    start = clean[len(clean) // 2]
    out = {start: (single[start], True)}

    def walk(cs):
        hist = [(start, (single[start][0] + single[start][1] - 1) / 2.0)]
        miss = 0
        for c in cs:
            pred = _predict(hist, c)
            rs = _runs(mask[:, c])
            if not rs:
                miss += 1
                continue
            best = min(rs, key=lambda r: 0 if r[0] <= pred <= r[1] - 1 else min(abs(pred - r[0]), abs(pred - r[1] + 1)))
            d = 0 if best[0] <= pred <= best[1] - 1 else min(abs(pred - best[0]), abs(pred - best[1] + 1))
            if d > max_jump + 3.0 * miss:
                miss += 1
                continue
            miss = 0
            if len(hist) >= 5:
                s = np.polyfit([h[0] for h in hist[-15:]], [h[1] for h in hist[-15:]], 1)[0]
            else:
                s = 0.0
            expect = lw * np.sqrt(1 + s * s)
            isclean = len(rs) == 1 or best[1] - best[0] <= expect + 4
            isclean = isclean and best[1] - best[0] <= expect + 4
            out[c] = (best, isclean)
            if best[1] - best[0] <= max(expect + 4, 3 * lw):
                hist.append((c, (best[0] + best[1] - 1) / 2.0))
    walk(range(start + 1, c_hi + 1))
    walk(range(start - 1, c_lo - 1, -1))
    return out, lw


def chains(lab, sl, solid_label, min_size=20):
    dashes = []
    for k, s in enumerate(sl, start=1):
        if k == solid_label or s is None:
            continue
        h, w = s[0].stop - s[0].start, s[1].stop - s[1].start
        if h > 260 or w > 260:
            continue
        sub = lab[s] == k
        if sub.sum() < min_size:
            continue
        pts = {}
        for j in range(w):
            rr = np.flatnonzero(sub[:, j])
            if len(rr):
                pts[s[1].start + j] = (s[0].start + rr.mean(), float(rr.max() - rr.min() + 1))
        # leave out the rounded end caps, whose column centres are biased
        tmed = float(np.median([t for _, t in pts.values()]))
        trimmed = {c: v for c, v in pts.items() if v[1] >= 0.75 * tmed}
        dashes.append(trimmed if len(trimmed) >= 3 else pts)
    dashes.sort(key=lambda p: min(p))
    out = []
    for d in dashes:
        c0 = min(d)
        y0 = d[c0][0]
        best, bd = None, None
        for ch in out:
            last = max(ch)
            gap = c0 - last
            if gap < -10 or gap > 300:
                continue
            cs = [c for c in ch if c >= last - 150]
            preds = [ch[last][0]]
            if len(cs) >= 5:
                k, m = np.polyfit(cs, [ch[c][0] for c in cs], 1)
                preds.append(k * c0 + m)
            cs = [c for c in ch if c >= last - 40]
            if len(cs) >= 5:
                k, m = np.polyfit(cs, [ch[c][0] for c in cs], 1)
                preds.append(k * c0 + m)
            diff = min(abs(pr - y0) for pr in preds)
            if diff <= 10 + 0.06 * max(gap, 0) and (bd is None or diff < bd):
                best, bd = ch, diff
        if best is None:
            out.append(dict(d))
        else:
            best.update(d)
    # join chains broken at a corner: one ending within 150 px before another starts, their facing
    # centres within 15 px + 15% of the gap (the closest such pair first)
    while True:
        pairs = []
        for i, a in enumerate(out):
            for j, b in enumerate(out):
                if i == j:
                    continue
                a1, b0 = max(a), min(b)
                gap = b0 - a1
                if 0 < gap <= 150 and abs(a[a1][0] - b[b0][0]) <= 15 + 0.15 * gap:
                    pairs.append((gap, i, j))
        if not pairs:
            break
        _, i, j = min(pairs)
        out[i].update(out[j])
        del out[j]
    return out


def _interp(pts, c, lw, slope=0.0):
    """Centre and half-interval (px) of a chain or trace given as col -> (centre, thickness)."""
    if c in pts:
        y, t = pts[c]
        expect = lw * np.sqrt(1 + slope * slope)
        if t <= expect + 4:
            return y, 2.0, "line"
        return y, max(2.0, (t - expect) / 2.0 + 2.0), "crossed"
    cols = sorted(pts)
    lefts = [k for k in cols if k < c]
    rights = [k for k in cols if k > c]
    if lefts and rights:
        a, b = lefts[-1], rights[0]
        ya, yb = pts[a][0], pts[b][0]
        y = ya + (yb - ya) * (c - a) / (b - a)
        return y, 3.0 + 0.01 * (b - a), f"gap {b - a} px"
    side = lefts if lefts else rights
    near = side[-60:] if lefts else side[:60]
    dist = abs(c - (near[-1] if lefts else near[0]))
    if dist > 80:
        return None, None, f"line not found within {dist} px"
    k, m = np.polyfit(near, [pts[q][0] for q in near], 1)
    return k * c + m, 4.0 + 0.03 * dist, f"extrapolated {dist} px"


def _slope(pts, c):
    cs = [k for k in pts if abs(k - c) <= 30]
    if len(cs) < 3:
        return 0.0
    return float(np.polyfit(cs, [pts[k][0] for k in cs], 1)[0])


def read_spec(image, at, spec):
    cal = calibrate(image, spec)
    xa, xb, xm = cal["x"]
    ya, yb, ym = cal["y"]
    k = ink(cal)
    lab, sl = components(k)
    widths = [(s[1].stop - s[1].start) if s is not None else 0 for s in sl]
    solid_label = int(np.argmax(widths)) + 1
    solid_mask = lab == solid_label
    tr, lw = trace_solid(solid_mask)
    solid_pts = {c: ((r[0] + r[1] - 1) / 2.0, float(r[1] - r[0])) for c, (r, isclean) in tr.items() if isclean}
    solid_all = {c: ((r[0] + r[1] - 1) / 2.0, float(r[1] - r[0])) for c, (r, isclean) in tr.items()}
    curve = spec["curve"]
    if curve == "solid":
        pts = solid_all
    else:
        top, bottom, left, right = cal["box"]
        chs = [ch for ch in chains(lab, sl, solid_label) if max(ch) - min(ch) >= 0.4 * (right - left)]
        chs.sort(key=lambda ch: np.median([v[0] for v in ch.values()]))
        if len(chs) != spec["n_dash"]:
            raise ValueError(f"found {len(chs)} dashed lines, expected {spec['n_dash']}")
        pts = chs[spec["dash"]]
    out = []
    for x in at:
        c = int(round((x - xa) / xb))
        if spec.get("markers") and curve == "solid":
            R = spec.get("marker_r", 45)
            ref = {q: v for q, v in solid_pts.items() if R + 5 <= abs(q - c) <= R + 120}
            if len(ref) < 10:
                out.append({"x": x, "y": None, "note": "no clean line either side of the marker"})
                continue
            kk, mm = np.polyfit(list(ref), [v[0] for v in ref.values()], 1)
            pred = kk * c + mm
            rows = np.flatnonzero(solid_mask[:, c])
            rows = rows[np.abs(rows - pred) <= R + 20]
            if len(rows) == 0 or rows.max() - rows.min() < 1.5 * lw:
                out.append({"x": x, "y": None, "note": "no marker found at this column"})
                continue
            yc = (rows.min() + rows.max()) / 2.0
            half, state = 3.0, f"marker centre (edges {rows.min()}-{rows.max()})"
            slope = kk
        else:
            slope = _slope(pts, c)
            yc, half, state = _interp(pts, c, lw, slope)
            if yc is None:
                out.append({"x": x, "y": None, "note": state})
                continue
        pad = half + ym + 1.0 + abs(slope) * xm
        lo, hi = yc - pad, yc + pad
        v, v1, v2 = ya + yb * yc, ya + yb * lo, ya + yb * hi
        out.append({"x": x, "y": float(v), "lo": float(min(v1, v2)), "hi": float(max(v1, v2)),
                    "px": [float(c), float(yc)], "px_lo": float(lo), "px_hi": float(hi),
                    "note": f"{state}; x misfit {xm:.1f} px, y misfit {ym:.1f} px"})
    return out


def load_and_read(image, at, spec):
    return read_spec(image, at, spec)
