"""Shared reading code for the figures of rota2023 (MATLAB and GraphPad plots embedded as raster
images, rendered by the build at the reading's dpi; the embedded images are coarser than the
render, so edges are blurred over several pixels).

Calibration, from the image:
- the axes are the dark lines (grey level under `thr`) whose longest run spans most of the crop:
  the y axis the leftmost such column group, the x axis the lowest such row group (a line is a few
  pixels thick; its centre is used);
- ticks are short dark runs leaving an axis line, inward or outward (as the plot draws them),
  between `tmin` and `tmax` px long, away from markers (a marker is wider than a tick);
- the evenly spaced subset of the tick candidates (boxgraph.digitize.regular_ticks; in decades on a
  log axis) is matched to the printed labels in order, lowest first. When the plot draws ticks at
  every label and between them, every k-th tick carries a label. A straight line (in log10 for a
  log axis) is fitted; its largest misfit in px widens every interval.
"""

import numpy as np
from scipy import ndimage as ndi

from boxgraph.digitize import regular_ticks


def gray(image):
    return image[..., :3].astype(float).mean(axis=2)


def runs(v):
    d = np.diff(np.concatenate([[0], np.asarray(v, int), [0]]))
    return list(zip(np.flatnonzero(d == 1).tolist(), np.flatnonzero(d == -1).tolist()))


def longest(v, gap=2):
    best, start, last = 0, None, None
    for i, x in enumerate(list(v) + [False] * (gap + 2)):
        if x:
            if start is None:
                start = i
            last = i
        elif start is not None and i - last > gap:
            best = max(best, last + 1 - start)
            start = None
    return best


def lines(ink, axis, frac):
    """Centres of groups of rows (axis=0) or columns (axis=1) whose longest ink run exceeds frac of
    the crop's extent along them: (start, end) of each group, in order."""
    if axis == 0:
        L = np.array([longest(ink[r]) for r in range(ink.shape[0])])
        n = ink.shape[1]
    else:
        L = np.array([longest(ink[:, c]) for c in range(ink.shape[1])])
        n = ink.shape[0]
    return runs(L > frac * n)


class Axis:
    def __init__(self, pos, vals, scale, name):
        pos = np.asarray(pos, float)
        u = np.log10(vals) if scale == "log10" else np.asarray(vals, float)
        self.b, self.a = np.polyfit(pos, u, 1)
        self.scale = scale
        self.mis = float(np.max(np.abs(pos - (u - self.a) / self.b)))
        self.pos, self.vals, self.name = pos.tolist(), list(vals), name

    def value(self, p):
        u = self.a + self.b * p
        return float(10 ** u) if self.scale == "log10" else float(u)

    def pixel(self, v):
        u = np.log10(v) if self.scale == "log10" else v
        return float((u - self.a) / self.b)

    def per_px(self, p):
        """Size of one pixel in axis units at pixel p."""
        return abs(self.value(p + 0.5) - self.value(p - 0.5))


def tick_candidates(ink, line, along, side, tmin, tmax, lo, hi, maxw=30):
    """Positions along an axis line (rows line[0]:line[1] for an x axis, along='x'; columns for a y
    axis) of ink runs leaving it on `side` (+1: down/right, -1: up/left) with length in [tmin, tmax]
    and width under maxw px, restricted to positions lo..hi."""
    s, e = line
    out = []
    n = ink.shape[1] if along == "x" else ink.shape[0]
    length = np.zeros(n, int)
    for p in range(max(lo, 0), min(hi, n)):
        k = 0
        r = (e if side > 0 else s - 1)
        while True:
            rr = r + side * k
            if along == "x":
                if rr < 0 or rr >= ink.shape[0] or not ink[rr, p]:
                    break
            else:
                if rr < 0 or rr >= ink.shape[1] or not ink[p, rr]:
                    break
            k += 1
        length[p] = k
    for a, b in runs((length >= tmin) & (length <= tmax)):
        if b - a <= maxw:
            out.append((a + b - 1) / 2.0)
    return out


def fit_axis(cands, labels, scale, name, every=None):
    """Match the evenly spaced subset of candidates to the printed labels (lowest value first;
    cands in the direction of increasing value)."""
    # the embedded raster is resampled: a tick lands up to a few px from its even place
    c = sorted(cands)
    sp = np.diff(c)
    if len(c) == len(labels) and every is None and len(sp) and np.all(np.abs(sp - sp.mean()) < 0.1 * sp.mean()):
        return Axis(c, labels, scale, name)  # one candidate per label, evenly spaced to 10%
    reg = regular_ticks(c, tol=8.0, min_gap=40)
    if every == "high":
        # some low ticks are hidden (under markers): the highest tick is the last label, and the
        # ticks found are the labels counted down from it
        if len(reg) > len(labels):
            raise RuntimeError(f"{name}: {len(reg)} ticks for {len(labels)} labels: {reg}")
        return Axis(reg, labels[len(labels) - len(reg):], scale, name)
    if every is None:
        if (len(reg) - 1) % (len(labels) - 1):
            raise RuntimeError(f"{name}: {len(reg)} ticks do not fit {len(labels)} labels: {reg}")
        every = (len(reg) - 1) // (len(labels) - 1)
    pos = reg[::every]
    if len(pos) != len(labels):
        raise RuntimeError(f"{name}: {len(pos)} labelled ticks for {len(labels)} labels: {reg}")
    return Axis(pos, labels, scale, name)


def calibrate_box(image, x_labels, y_labels, x_scale="linear", y_scale="linear", thr=190,
                  x_every=None, y_every=None, ends=(True, True, True, True), frac=(0.5, 0.4), x_top=False, line_thr=None):
    """A MATLAB plot with its box drawn: the four frame lines are dark lines spanning most of the
    crop; ticks point inward from the bottom (x) and left (y) lines. Candidates are the inward
    ticks more than 15 px from a frame line, and the frame lines' centres where the plot's limit is
    a printed label (`ends`: x low, x high, y low, y high)."""
    ink = gray(image) < thr
    if line_thr == "neutral":  # coloured faces (bars) are not frame lines: grey ink only
        im = image[..., :3].astype(int)
        lk = ink & (im.max(axis=2) - im.min(axis=2) < 40)
    else:
        lk = ink if line_thr is None else gray(image) < line_thr
    rows = lines(lk, 0, frac[0])
    cols = lines(lk, 1, frac[1])
    top, bot = rows[0], rows[-1]
    left, right = cols[0], cols[-1]
    yc = lambda ln: (ln[0] + ln[1] - 1) / 2.0  # noqa: E731
    xb, xt = yc(left), yc(right)
    yb, ytp = yc(bot), yc(top)
    if x_top:  # bars cover the bottom ticks: use the top frame's, pointing down
        xc = [p for p in tick_candidates(ink, top, "x", 1, 6, 80, left[1], right[0])
              if abs(p - xb) > 15 and abs(p - xt) > 15]
    else:
        xc = [p for p in tick_candidates(ink, bot, "x", -1, 6, 80, left[1], right[0])
              if abs(p - xb) > 15 and abs(p - xt) > 15]
    ycand = [p for p in tick_candidates(ink, left, "y", 1, 6, 80, top[1], bot[0])
             if abs(p - yb) > 15 and abs(p - ytp) > 15]
    xs = ([xb] if ends[0] else []) + xc + ([xt] if ends[1] else [])
    ys = ([yb] if ends[2] else []) + ycand + ([ytp] if ends[3] else [])
    x = fit_axis(xs, x_labels, x_scale, "x", x_every)
    # y: rows increase downward, values upward: candidates from the bottom up
    y = fit_axis_desc(ys, y_labels, y_scale, "y", y_every)
    return dict(x=x, y=y, box=(xb, ytp, xt, yb), ink=ink)


def fit_axis_desc(cands, labels, scale, name, every=None):
    """As fit_axis for an axis whose value grows as the pixel coordinate falls (a y axis)."""
    neg = [-c for c in cands]
    ax = fit_axis(neg, labels, scale, name, every)
    return Axis([-p for p in ax.pos], ax.vals, scale, name)


def blobs(mask, min_area=50):
    lab, n = ndi.label(mask)
    out = []
    for i, sl in enumerate(ndi.find_objects(lab), start=1):
        m = lab[sl] == i
        a = int(m.sum())
        if a < min_area:
            continue
        rr, cc = np.nonzero(m)
        out.append(dict(area=a, rows=rr + sl[0].start, cols=cc + sl[1].start,
                        r0=sl[0].start, r1=sl[0].stop, c0=sl[1].start, c1=sl[1].stop))
    return out


def kmeans(pts, k, iters=50):
    """Deterministic k-means of pixel coordinates: seeds spread along the principal axis."""
    m = pts.mean(0)
    if k == 1:
        return m[None, :]
    u, s, vt = np.linalg.svd(pts - m, full_matrices=False)
    proj = (pts - m) @ vt[0]
    qs = np.quantile(proj, (np.arange(k) + 0.5) / k)
    cen = np.array([pts[np.argmin(np.abs(proj - q))] for q in qs], float)
    for _ in range(iters):
        d = ((pts[:, None, :] - cen[None, :, :]) ** 2).sum(2)
        lab = d.argmin(1)
        new = np.array([pts[lab == j].mean(0) if np.any(lab == j) else cen[j] for j in range(k)])
        if np.allclose(new, cen):
            break
        cen = new
    return cen


KERNEL = [None]  # the marker shape in use (pixel offsets from its centroid), None for disks


def disks(mask, min_area=200, dark=None, kernel=False):
    """Centres of filled round markers in a mask. The single-marker area is the median area of the
    components whose bounding box is about square (isolated markers); a component of n times that
    area is n overlapping markers, split by k-means (their centres are then pulled towards each
    other by up to a third of a radius: the note says so and the interval widens)."""
    bs = blobs(mask, min_area)
    if kernel is not None and kernel is not False:
        # markers of another shape: the template is the series' own marker in the legend
        KERNEL[0] = kernel
        A1 = float(len(kernel))
    else:
        KERNEL[0] = None
        single = [b["area"] for b in bs
                  if abs((b["r1"] - b["r0"]) - (b["c1"] - b["c0"])) <= 0.12 * max(b["r1"] - b["r0"], b["c1"] - b["c0"])]
        A1 = float(np.median(single))
    R = float(np.sqrt(A1 / np.pi))
    out = []
    for b in bs:
        frac = b["area"] / A1
        pts = np.stack([b["rows"], b["cols"]], 1).astype(float)
        if frac < 1.25:
            c = pts.mean(0)
            out.append(dict(row=float(c[0]), col=float(c[1]), k=1, area=b["area"]))
            continue
        # a group: overlapping disks cover less than k separate ones, so k runs from the area
        # ratio upward; each trial is refined so that the union of disks of radius R matches the
        # group's mask, and the smallest k whose match is within 1% of the best is kept
        r0, c0 = b["r0"] - 2, b["c0"] - 2
        shape = (b["r1"] - r0 + 2, b["c1"] - c0 + 2)
        target = np.zeros(shape, bool)
        target[b["rows"] - r0, b["cols"] - c0] = True
        trials = []
        for k in range(max(2, int(round(frac))), int(np.ceil(frac)) + 3):
            cen = refine(kmeans(pts, k) - [r0, c0], target, R)
            gaps = [np.hypot(*(cen[i] - cen[j])) for i in range(k) for j in range(i)]
            if min(gaps) < 0.5 * R:
                continue  # the outline cannot show a marker this close to another (the colour can)
            trials.append((iou(cen, target, R), k, cen))
        if not trials:
            trials = [(0.0, 1, pts.mean(0)[None, :] - [r0, c0])]
        best = max(t[0] for t in trials)
        s, k, cen = min((t for t in trials if t[0] >= best - 0.01), key=lambda t: t[1])
        for c in cen:
            out.append(dict(row=float(c[0] + r0), col=float(c[1] + c0), k=k, area=b["area"], iou=s))
    if dark is not None:
        out = _coincident(out, bs, dark, R, A1)
    return out, R


def _coincident(found, bs, dark, R, A1):
    """Markers drawn exactly over another: the markers are semi-transparent, so where two overlap the
    colour is darker (`dark`). Dark area beyond what the fitted disks' overlaps explain, by more than
    half a marker, is that many hidden markers, placed at the centroid of the unexplained dark pixels."""
    H, W = dark.shape
    out = list(found)
    for b in bs:
        mine = [d for d in found if b["r0"] <= d["row"] < b["r1"] and b["c0"] <= d["col"] < b["c1"]]
        r0, c0 = b["r0"] - 2, b["c0"] - 2
        shape = (b["r1"] - r0 + 2, b["c1"] - c0 + 2)
        yy, xx = np.mgrid[0:shape[0], 0:shape[1]]
        cover = np.zeros(shape, int)
        for d in mine:
            cover += ((yy - (d["row"] - r0)) ** 2 + (xx - (d["col"] - c0)) ** 2 <= R * R)
        blob = np.zeros(shape, bool)
        blob[b["rows"] - r0, b["cols"] - c0] = True
        dk = blob & dark[max(r0, 0):r0 + shape[0], max(c0, 0):c0 + shape[1]][:shape[0], :shape[1]] \
            if r0 >= 0 and c0 >= 0 else blob & False
        extra = dk & (cover < 2)
        n = int(round(extra.sum() / A1))
        if n >= 1 and extra.sum() > 0.5 * A1:
            rr, cc = np.nonzero(extra)
            for _ in range(n):
                out.append(dict(row=float(rr.mean() + r0), col=float(cc.mean() + c0), k=len(mine) + n,
                                area=b["area"], hidden=True))
    return out


def _union(cen, shape, R):
    m = np.zeros(shape, bool)
    if KERNEL[0] is not None:
        for r, c in cen:
            rr = KERNEL[0][:, 0] + int(round(r))
            cc = KERNEL[0][:, 1] + int(round(c))
            ok = (rr >= 0) & (rr < shape[0]) & (cc >= 0) & (cc < shape[1])
            m[rr[ok], cc[ok]] = True
        return m
    yy, xx = np.mgrid[0:shape[0], 0:shape[1]]
    for r, c in cen:
        m |= (yy - r) ** 2 + (xx - c) ** 2 <= R * R
    return m


def iou(cen, target, R):
    m = _union(cen, target.shape, R)
    return float((m & target).sum() / (m | target).sum())


def refine(cen, target, R, passes=4):
    """Move each centre by whole pixels (steps 4, 2, 1) while the union of disks matches the mask
    better (intersection over union)."""
    cen = np.array(cen, float)
    cur = iou(cen, target, R)
    for step in (4, 2, 1):
        for _ in range(passes):
            moved = False
            for i in range(len(cen)):
                for dr, dc in ((step, 0), (-step, 0), (0, step), (0, -step)):
                    trial = cen.copy()
                    trial[i] += (dr, dc)
                    s = iou(trial, target, R)
                    if s > cur + 1e-9:
                        cen, cur, moved = trial, s, True
            if not moved:
                break
    return cen


def blue(image):
    """The MATLAB default blue (0, 114, 189), drawn semi-transparent: blue well above red."""
    im = image[..., :3].astype(int)
    return (im[..., 2] - im[..., 0] > 70) & (im[..., 2] > 120)


def inside(mask, box, inset=3):
    c0, r0, c1, r1 = box
    out = np.zeros_like(mask)
    out[int(r0) + inset:int(r1) - inset + 1, int(c0) + inset:int(c1) - inset + 1] = \
        mask[int(r0) + inset:int(r1) - inset + 1, int(c0) + inset:int(c1) - inset + 1]
    return out


def dark_blue(image):
    """Where two semi-transparent blue markers overlap: red channel under 30 (a single marker over
    paper has red about 45-75)."""
    im = image[..., :3].astype(int)
    return blue(image) & (im[..., 0] < 30)


def outline_markers(cal, mask, exclude, total_min=0.85, open_min=0.5, extra_err=0.0):
    """Open (or line) markers of one series, found by their strokes: the template is the series'
    marker in the legend (the largest component of `mask` inside the legend box `exclude`), as
    stroke pixels relative to its centroid. For every pixel the share of the template's strokes
    that is ink is computed (by correlation). Markers are then taken greedily, best first: a centre
    needs nearly all its strokes in ink (`total_min`, counting strokes of other markers drawn over
    it) and at least `open_min` of them not yet explained by a marker already taken (a marker drawn
    over another hides part of it, never all of it unless they coincide). The centre is the
    score-weighted centroid of the peak's neighbourhood above 95% of it. Its interval: 2 px plus
    the calibration misfit plus `extra_err` px; 'partly hidden' markers are noted."""
    from scipy.signal import fftconvolve
    x, y = cal["x"], cal["y"]
    m = inside(mask, cal["box"])
    e0, f0, e1, f1 = (int(v) for v in exclude)
    leg = np.zeros_like(m)
    leg[max(f0, 0):f1 + 1, max(e0, 0):e1 + 1] = m[max(f0, 0):f1 + 1, max(e0, 0):e1 + 1]
    t = max(blobs(leg, 50), key=lambda b: b["area"])
    m[max(f0, 0):f1 + 1, max(e0, 0):e1 + 1] = False
    rr = t["rows"] - t["r0"]
    cc = t["cols"] - t["c0"]
    T = np.zeros((t["r1"] - t["r0"], t["c1"] - t["c0"]))
    T[rr, cc] = 1.0
    cr, cc0 = rr.mean(), cc.mean()  # the template's centroid within T
    # correlation: kernel flipped for convolution; score[p] = share of strokes in ink with the
    # template's centroid at p
    K = T[::-1, ::-1] / T.sum()
    H, W = m.shape

    def corr(a):
        s = fftconvolve(a.astype(float), K, mode="full")
        # full output index of the template's top-left at (i, j) is (i + h - 1, j + w - 1)
        h, w = T.shape
        oi, oj = int(round(cr)), int(round(cc0))
        out = np.zeros((H, W))
        out[:, :] = s[h - 1 - oi:h - 1 - oi + H, w - 1 - oj:w - 1 - oj + W]
        return out

    total = corr(m)
    explained = np.zeros_like(m)
    found = []
    dil = ndi.binary_dilation
    while True:
        score = corr(m & ~explained)
        score[(total < total_min)] = 0
        k = int(np.argmax(score))
        r, c = divmod(k, W)
        if score[r, c] < open_min:
            break
        win = score[max(r - 8, 0):r + 9, max(c - 8, 0):c + 9]
        wr, wc = np.nonzero(win >= 0.95 * score[r, c])
        w = win[wr, wc]
        rc = float((wr * w).sum() / w.sum()) + max(r - 8, 0)
        ccn = float((wc * w).sum() / w.sum()) + max(c - 8, 0)
        found.append(dict(row=rc, col=ccn, score=float(score[r, c]), total=float(total[r, c])))
        stamp = np.zeros_like(m)
        pr = (rr - cr + rc).round().astype(int)
        pc = (cc - cc0 + ccn).round().astype(int)
        ok = (pr >= 0) & (pr < H) & (pc >= 0) & (pc < W)
        stamp[pr[ok], pc[ok]] = True
        explained |= dil(stamp, iterations=2) & m
    out = []
    for d in sorted(found, key=lambda d: (d["col"], d["row"])):
        err = 2.0 + extra_err + max(x.mis, y.mis)
        lo, hi = y.value(d["row"] + err), y.value(d["row"] - err)
        note = (f"marker at column {d['col']:.0f}, row {d['row']:.0f}; x +/- {x.per_px(d['col']) * err:.3g}; "
                f"{d['total']:.0%} of its strokes in ink")
        if d["score"] < 0.9:
            note += f"; partly hidden: {d['score']:.0%} of its strokes not explained by other markers"
        out.append({"x": x.value(d["col"]), "y": y.value(d["row"]), "lo": min(lo, hi), "hi": max(lo, hi),
                    "px": [d["col"], d["row"]], "px_lo": d["row"] - err, "px_hi": d["row"] + err, "note": note})
    return out


def legend_box(cal):
    """The legend's frame inside the plot: the dark row groups strictly between the plot's top and
    bottom frame lines whose longest run spans over 30% of the plot width, and the extent of that
    run; returned as (c0, r0, c1, r1) with a 10 px margin, or None."""
    ink = cal["ink"]
    c0, r0, c1, r1 = cal["box"]
    W = int(c1 - c0)
    rows = [g for g in runs(np.array([longest(ink[r, int(c0) + 5:int(c1) - 5]) for r in range(ink.shape[0])]) > 0.3 * W)
            if g[0] > r0 + 15 and g[1] < r1 - 15]
    if len(rows) < 2:
        return None
    top, bot = rows[0], rows[-1]
    r = (top[0] + top[1]) // 2
    seg = runs(ink[r, int(c0) + 5:int(c1) - 5])
    s, e = max(seg, key=lambda t: t[1] - t[0])
    return (float(s + int(c0) + 5) - 10, float(top[0]) - 10, float(e + int(c0) + 5) + 10, float(bot[1]) + 10)


def scatter(cal, mask, min_area=200, dark=None, kernel=False, exclude=None, extra_err=0.0):
    """Markers in `mask` inside the plot box (less the `exclude` box: a legend), as readings (x, y)
    sorted by x. With `kernel`, markers of any shape (the shape taken from the isolated markers);
    otherwise disks. The interval: 2 px for a centroid plus the calibration misfit plus
    `extra_err` px; for markers split out of an overlapping group, a further third of the marker
    radius; for a marker hidden under another, half a radius."""
    x, y = cal["x"], cal["y"]
    m = inside(mask, cal["box"])
    if exclude is not None:
        e0, f0, e1, f1 = (int(v) for v in exclude)
        if kernel:
            # the template: the largest component of the mask inside the legend (its marker)
            leg = np.zeros_like(m)
            leg[max(f0, 0):f1 + 1, max(e0, 0):e1 + 1] = m[max(f0, 0):f1 + 1, max(e0, 0):e1 + 1]
            t = max(blobs(leg, 50), key=lambda b: b["area"])
            kernel = np.round(np.stack([t["rows"] - t["rows"].mean(), t["cols"] - t["cols"].mean()], 1)).astype(int)
        m[max(f0, 0):f1 + 1, max(e0, 0):e1 + 1] = False
    ds, R = disks(m, min_area, None if dark is None else inside(dark, cal["box"]),
                  kernel=kernel if kernel is not False else None)
    out = []
    for d in sorted(ds, key=lambda d: (d["col"], d["row"])):
        err = 2.0 + extra_err + max(x.mis, y.mis) + (R / 2.0 if d.get("hidden") else R / 3.0 if d["k"] > 1 else 0.0)
        xv, yv = x.value(d["col"]), y.value(d["row"])
        lo, hi = y.value(d["row"] + err), y.value(d["row"] - err)
        note = f"marker at column {d['col']:.0f}, row {d['row']:.0f}; x +/- {x.per_px(d['col']) * err:.3g}"
        if d.get("hidden"):
            note += "; a marker drawn over another, found by the darker overlap colour"
        elif d["k"] > 1:
            note += f"; one of {d['k']} overlapping markers, centres fitted to the group's outline"
        out.append({"x": xv, "y": yv, "lo": min(lo, hi), "hi": max(lo, hi), "px": [d["col"], d["row"]],
                    "px_lo": d["row"] - err, "px_hi": d["row"] + err, "note": note})
    return out
