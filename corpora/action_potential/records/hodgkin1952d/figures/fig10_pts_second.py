"""Second, independent reading of Fig. 10 (p. 19): the open markers (h_inf of axons 38, 39, 39*).

Method, all from the image:
- the three axis lines (left ordinate, right ordinate, abscissa) are fitted as straight lines; the
  drawing is slightly turned and its two ordinates lean a little differently;
- ordinate: the ticks 0.1 ... 1.0 of the left axis and 0.1 ... 0.9 of the right axis (its 1.0 has no
  tick of its own: the curve ends there) are fitted together, h linear in row, column and their product;
- abscissa: the ticks -100 ... 50 mV (the one at -30 is hidden under markers, and the one at -40
  touches a marker: both are left out); a position is carried down to the abscissa along the local
  lean of the ordinates;
- markers: the three legend markers (circle 38, square 39, triangle 39*) are the templates. Each
  enclosed white region of the plot starts a match: the template, at several sizes, is slid around
  it, and the size and position with the least disagreement (template stroke on paper, template
  interior on ink, white region outside the interior) are kept. The circles were drawn on top, so
  they are matched first and the part of a square under a circle is not counted. The position is
  the centroid of the template's filled outline. White regions closed in between markers, curve and
  abscissa match badly, or land on a marker already found, and are dropped.
"""
import numpy as np
from scipy import ndimage as ndi, signal
from scipy.spatial import ConvexHull

X_LABELS = [v for v in range(-100, 51, 10) if v not in (-40, -30)]

SIZES = (0.84, 0.88, 0.92, 0.96, 1.0, 1.04, 1.08, 1.12, 1.16)            # of a plotted marker, relative to the legend's


def _runs(v):
    d = np.diff(np.concatenate([[0], np.asarray(v).astype(int), [0]]))
    return list(zip(np.flatnonzero(d == 1).tolist(), (np.flatnonzero(d == -1) - 1).tolist()))


def _line(t, u):
    """u = p[0] t + p[1], least squares with outliers clipped."""
    t, u = np.asarray(t, float), np.asarray(u, float)
    keep = np.ones(len(t), bool)
    for _ in range(8):
        p = np.polyfit(t[keep], u[keep], 1)
        res = np.abs(u - np.polyval(p, t))
        keep = res < max(2.0, 3 * np.median(res[keep]))
    return p


def _ordinate(ink, c0, c1):
    rows, mid, wid = [], [], []
    for r in range(150, 2850):
        for a, b in _runs(ink[r, c0:c1]):
            if 10 <= b - a + 1 <= 30:
                rows.append(r)
                mid.append(c0 + (a + b + 1) / 2)
                wid.append(b - a + 1)
    return _line(rows, mid), float(np.median(wid))


def _ordinate_ticks(ink, p, w, side):
    prof = []
    for r in range(150, 2850):
        e = np.polyval(p, r) + side * w / 2
        a, b = sorted((int(e + side * 12), int(e + side * 26)))
        prof.append(ink[r, a:b].mean() > 0.6)
    rows = [150 + (a + b + 1) / 2 for a, b in _runs(prof) if 8 <= b - a + 1 <= 30]
    return [(np.polyval(p, r) + side * (w / 2 + 19), r) for r in rows]


def calibrate(ink):
    h, w = ink.shape
    left, wl = _ordinate(ink, 50, 125)
    right, wr = _ordinate(ink, 4660, 4760)
    cols, mid, wid = [], [], []
    for c in range(150, 4600):
        for a, b in _runs(ink[2920:3010, c]):
            if 10 <= b - a + 1 <= 26:
                cols.append(c)
                mid.append(2920 + (a + b + 1) / 2)
                wid.append(b - a + 1)
    base = _line(cols, mid)
    wx = float(np.median(wid))
    lt, rt = _ordinate_ticks(ink, left, wl, 1), _ordinate_ticks(ink, right, wr, -1)
    if len(rt) == 10:
        rt = rt[1:]                                    # the curve's end at 1.0 is not a tick
    if (len(lt), len(rt)) != (10, 9):
        raise ValueError(f"ordinate ticks: {len(lt)} left, {len(rt)} right")
    pts = np.array(lt + rt)
    lab = np.array([1.0 - 0.1 * i for i in range(10)] + [0.9 - 0.1 * i for i in range(9)])
    C, R = pts[:, 0] / w, pts[:, 1] / h
    ky = np.linalg.lstsq(np.column_stack([np.ones_like(C), R, C, R * C]), lab, rcond=None)[0]
    cal = {"left": left, "right": right, "base": base, "ky": ky, "shape": (h, w)}
    # abscissa ticks, in a band above the line
    prof = np.zeros(w, bool)
    for c in range(200, 4600):
        top = np.polyval(base, c) - wx / 2
        prof[c] = ink[int(top - 28):int(top - 12), c].mean() > 0.7
    found = [(a + b + 1) / 2 for a, b in _runs(prof) if 8 <= b - a + 1 <= 30]
    step = (found[-1] - found[0]) / 15                 # the first is -100, the last 50
    cs = []
    for v in X_LABELS:
        want = found[0] + step * (v + 100) / 10
        c = min(found, key=lambda q: abs(q - want))
        if abs(c - want) > 0.12 * step:
            raise ValueError(f"no abscissa tick near {v}")
        cs.append(_foot(cal, c, np.polyval(base, c) - wx / 2 - 20))
    cal["kx"] = np.polyfit(cs, X_LABELS, 1)
    cal["x_misfit"] = float(np.abs(np.polyval(cal["kx"], cs) - X_LABELS).max())
    cal["y_misfit"] = float(max(abs(_h(cal, c, r) - v) for (c, r), v in zip(pts, lab)))
    cal["h_at_axis"] = [_h(cal, c, np.polyval(base, c)) for c in (200, 2400, 4600)]   # should be 0: a check
    return cal


def _foot(cal, c, r):
    """Column where (c, r) meets the abscissa, going along the ordinates' local lean."""
    cl, cr = np.polyval(cal["left"], r), np.polyval(cal["right"], r)
    lean = cal["left"][0] + (cal["right"][0] - cal["left"][0]) * (c - cl) / (cr - cl)
    return c + lean * (np.polyval(cal["base"], c) - r)


def _h(cal, c, r):
    h, w = cal["shape"]
    return float(cal["ky"] @ np.array([1.0, r / h, c / w, r * c / h / w]))


def _templates(ink):
    """The three legend markers, from the top: circle, square, triangle."""
    lab, _ = ndi.label(ink)
    got = []
    for i, sl in enumerate(ndi.find_objects(lab), start=1):
        r0, r1, c0, c1 = sl[0].start, sl[0].stop, sl[1].start, sl[1].stop
        if not (1380 < c0 and c1 < 1530 and 550 < r0 and r1 < 1100 and 50 < r1 - r0 < 110):
            continue
        m = np.pad(lab[sl] == i, 1)
        full = ndi.binary_fill_holes(m)
        rr, cc = np.nonzero(full)
        got.append((r0, {"stroke": m, "hole": full & ~m, "full": full, "r": rr.mean(), "c": cc.mean()}))
    if len(got) != 3:
        raise ValueError(f"{len(got)} legend markers")
    return dict(zip(("circle", "square", "triangle"), [t for _, t in sorted(got, key=lambda g: g[0])]))


def _sized(t, k):
    """A template at k times its drawn size, its stroke keeping its width."""
    full = ndi.zoom(t["full"].astype(float), k, order=1) > 0.5
    full = np.pad(full, 1)
    width = t["stroke"].sum() / (0.5 * (_edge(t["full"]) + _edge(t["hole"])))
    hole = ndi.distance_transform_edt(full) > width
    rr, cc = np.nonzero(full)
    return {"stroke": full & ~hole, "hole": hole, "full": full, "r": rr.mean(), "c": cc.mean()}


def _edge(m):
    """Perimeter of a filled shape, from its convex hull."""
    hull = ConvexHull(np.argwhere(m))
    return hull.area                                   # in 2-D scipy calls the perimeter `area`


def _match(ink, sizes, m, sl0, hidden, reach=30):
    """Best size and position of a template around the white region m (at sl0).

    Disagreement, as a share of the template's visible part: its stroke on paper, its interior on
    ink, and the part of the white region that its interior leaves out."""
    rr, cc = np.nonzero(m)
    r, c = sl0[0].start + rr.mean(), sl0[1].start + cc.mean()
    fits = []
    for t in sizes:
        th, tw = t["stroke"].shape
        r0, c0 = int(round(r - t["r"])) - reach, int(round(c - t["c"])) - reach
        sl = (slice(r0, r0 + th + 2 * reach), slice(c0, c0 + tw + 2 * reach))
        region = np.zeros_like(ink[sl])
        ok = (rr + sl0[0].start - r0 >= 0) & (rr + sl0[0].start - r0 < region.shape[0]) & \
             (cc + sl0[1].start - c0 >= 0) & (cc + sl0[1].start - c0 < region.shape[1])
        region[rr[ok] + sl0[0].start - r0, cc[ok] + sl0[1].start - c0] = True
        seen, k = ~hidden[sl], ink[sl]
        cor = lambda a, b: signal.correlate(a.astype(float), b.astype(float), mode="valid", method="fft")
        bad = cor(~k & seen, t["stroke"]) + cor(k & seen, t["hole"]) + (len(rr) - cor(region, t["hole"]))
        cost = bad / np.maximum(cor(seen, t["full"]), 0.25 * t["full"].sum())
        fits.append((cost, r0 + t["r"] + 0.5, c0 + t["c"] + 0.5, r0, c0, t))
    low = min(f[0].min() for f in fits)
    near, best = [], None
    for cost, r0, c0, i0, j0, t in fits:               # every size and position almost as good
        for i, j in np.argwhere(cost <= low + 0.02):
            near.append((r0 + i, c0 + j))
        if best is None and cost.min() == low:
            i, j = np.unravel_index(np.argmin(cost), cost.shape)
            best = {"cost": float(low), "r": r0 + i, "c": c0 + j, "at": (i0 + i, j0 + j), "full": t["full"]}
    d = np.abs(np.array(near) - [best["r"], best["c"]]).max(axis=0)
    best["er"], best["ec"] = float(d[0]), float(d[1])
    return best


def markers(ink, cal):
    drawn = _templates(ink)
    temps = {n: [_sized(t, k) for k in SIZES] for n, t in drawn.items()}
    none = np.zeros_like(ink)
    lab, _ = ndi.label(~ink)
    seeds = []
    for i, sl in enumerate(ndi.find_objects(lab), start=1):
        m = lab[sl] == i
        if not 100 <= m.sum() <= 3000:
            continue
        rr, cc = np.nonzero(m)
        r, c = sl[0].start + rr.mean(), sl[1].start + cc.mean()
        if not (1700 < c < 4600 and 150 < r < np.polyval(cal["base"], c)):
            continue                                   # tick labels, the legend's markers
        if c < 2000 and r < 1100:
            continue                                   # the legend's text
        seeds.append((m, sl, int(m.sum())))
    hidden = none.copy()
    out, rest = [], []
    for m, sl, area in seeds:                          # whole circles first: they lie on top
        fits = {n: _match(ink, t, m, sl, none) for n, t in temps.items()}
        best = min(fits, key=lambda n: fits[n]["cost"])
        if best != "triangle" and area > 0.7 * drawn["circle"]["hole"].sum():
            best = "square" if _corners(m) > 0.3 else "circle"     # a whole interior shows its own shape
        f = fits["circle"]
        if best == "circle" and area > 0.7 * drawn["circle"]["hole"].sum():
            out.append(("circle", f, area))
            (i, j), t = f["at"], f["full"]
            hidden[i:i + t.shape[0], j:j + t.shape[1]] |= t
        else:
            rest.append((m, sl, area))
    under = []
    for m, sl, area in rest:
        name = "triangle" if _slant(m) > 0.2 else "square"
        under.append((name, _match(ink, temps[name], m, sl, hidden), area))
    taken = []
    for name, f, area in sorted(under, key=lambda u: u[1]["cost"]):
        # paper closed in by the curve, an axis or neighbouring markers, not by a marker's own stroke
        if f["cost"] > 0.3 or any(np.hypot(o["r"] - f["r"], o["c"] - f["c"]) < 40 for o in taken):
            continue
        taken.append(f)
        out.append((name, f, area))
    return out, drawn


def _slant(m):
    """How far the left edge of a white region leans in going up, as a share of its width. Every
    circle covers its square from the right, so a square's left edge is upright; a triangle's leans."""
    first = m.argmax(axis=1).astype(float)
    k = max(1, m.shape[0] // 3)
    return float((first[:k].mean() - first[-k:].mean()) / m.shape[1])


def _corners(m):
    """Share of the corners of a white region's bounding box that it fills: a square's does, a circle's does not."""
    a, b = max(2, m.shape[0] // 6), max(2, m.shape[1] // 6)
    return float(np.mean([q.mean() for q in (m[:a, :b], m[:a, -b:], m[-a:, :b], m[-a:, -b:])]))


def read(image, at):
    ink = np.asarray(image, float)[..., :3].mean(axis=2) < 128
    cal = calibrate(ink)
    found, temps = markers(ink, cal)
    res = []
    for name, f, area in found:
        r, c = f["r"], f["c"]
        part = area < 0.7 *temps[name]["hole"].sum()
        e = (6.0 if part else 4.0) + f["er"]
        y = _h(cal, c, r)
        dy = abs(_h(cal, c, r + e) - y) + cal["y_misfit"]
        axon = {"circle": "38", "square": "39", "triangle": "39*"}[name]
        res.append({"x": round(float(np.polyval(cal["kx"], _foot(cal, c, r))), 3), "y": round(y, 4),
                    "lo": round(y - dy, 4), "hi": round(y + dy, 4), "px": [float(c), float(r)],
                    "px_lo": float(r - e), "px_hi": float(r + e),
                    "note": f"open {name} (axon {axon})" + (", partly covered" if part else "")
                            + f"; legend marker matched, {f['cost']:.0%} of it disagreeing"})
    return sorted(res, key=lambda p: p["x"])
