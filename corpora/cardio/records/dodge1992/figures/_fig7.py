"""Shared reading code for Fig. 7 (PDF p. 9): scatter of BSA-normalized TCA (y, 0-30 mm2/m2) in
normal men against age (x, 10-70 years), four marker shapes (filled square, filled triangle, filled
circle, open circle; one per dominance group) and a dashed best-fit line.

The scan's tilt is measured and removed with boxgraph.digitize.deskew (it is below the 0.1 degree
threshold here, so the pixels are kept as they are).

Calibration, from the image:
- the frame: the outermost long vertical and horizontal ink lines;
- x: ticks hang below the x axis (centres of ink runs 2-25 px below it); the candidate nearest
  each sixth of the frame width (within 4% of the spacing) is matched to the labels 10, 20, ...,
  70 (the end ticks lie on the frame lines, as the labels 10 and 70 show);
- y: ticks stick out of both the left axis and the right frame (centres of ink runs 2-25 px
  outside them; the two sides do not all carry every tick). For each of the 7 positions 30, 25,
  ..., 0 (labels 0, 10, 20, 30, with unlabelled ticks halfway) the nearest candidate from either
  side within 4% of the spacing is used; a position with none on either side is left out.
A straight line is fitted to each axis; the largest misfit (px) widens every interval.

Markers (read_markers): the ink inside the frame (4 px in from the lines) with its holes filled
(so an open circle becomes a disc, even where the dashed line crosses it), then opened with a
21 x 21 px square: the dashed line, the inward ticks and thin strokes go; the markers stay.
Each connected component no larger than 75 px either way is one marker, read at the centre of its
bounding box (a plotted symbol is centred on its point). Its shape is classed by how much of its
bounding box it fills: square >= 0.9, disc 0.7-0.9, triangle < 0.7. The median size of each class
gives a template for it (square, disc, upward triangle).
A larger component is several overlapping markers. It is decomposed greedily: of all templates at
all positions, the one that covers the most still-uncovered blob pixels, less twice the pixels it
would put outside the blob, is placed; this repeats while a placement covers at least 55% of a
template's own area. Each placement is a marker at the template's centre.
Interval: 3 px + misfit for a separate marker, 8 px + misfit for one from a decomposed blob.

Dashed line (read_line): the ink inside the frame less the markers (the opened mask dilated by
6 px); its connected pieces no more than 20 px tall and 10-70 px long are dashes. A straight line
fitted to all of them (twice, dropping pieces more than 15 px off) keeps the dashes; at each x
position the dashes within 150 px are fitted with a straight line and evaluated there.
Interval: 2 px + twice the local scatter of the dash centres + misfit.
"""

import numpy as np
from scipy import ndimage

from boxgraph.digitize import deskew

INK = 128
OPEN = 15      # px, side of the square that opens the marker mask
ACCEPT = 0.3   # least share of a template's area a placement must newly cover
LEFT = 0.5     # stop when fewer uncovered blob pixels remain than this share of the smallest template


def _runs(v):
    d = np.diff(np.concatenate([[0], np.asarray(v, int), [0]]))
    return list(zip(np.flatnonzero(d == 1).tolist(), np.flatnonzero(d == -1).tolist()))


def _fit(p, v):
    p, v = np.array(p, float), np.array(v, float)
    b, a = np.polyfit(p, v, 1)
    return a, b, float(np.max(np.abs((v - (a + b * p)) / b)))


def _cands(band):
    return [(s + e - 1) / 2.0 for s, e in _runs(band) if e - s < 30]


def calibrate(image):
    img = deskew(np.asarray(image)[..., :3])
    ink = img.astype(float).mean(axis=2) < INK
    H, W = ink.shape
    vc = _runs(ink.sum(axis=0) > 0.6 * H)
    hr = _runs(ink.sum(axis=1) > 0.5 * W)
    (l0, l1), (r0, r1) = vc[0], vc[-1]
    (t0, t1), (b0, b1) = hr[0], hr[-1]
    xc = _cands(ink[b1 + 2: b1 + 25, :].sum(axis=0) >= 0.6 * 23)
    first, last = (l0 + l1 - 1) / 2.0, (r0 + r1 - 1) / 2.0
    step = (last - first) / 6
    xp, xv = [], []
    for i in range(7):
        t = first + i * step
        near = [c for c in xc if abs(c - t) <= 0.04 * step]
        if not near:
            raise RuntimeError(f"no x tick near {t:.1f} ({xc})")
        xp.append(min(near, key=lambda c: abs(c - t)))
        xv.append(10.0 + 10 * i)
    yc = (_cands(ink[:, l0 - 25: l0 - 2].sum(axis=1) >= 0.6 * 23)
          + _cands(ink[:, r1 + 2: r1 + 25].sum(axis=1) >= 0.6 * 23))
    top, bot = (t0 + t1 - 1) / 2.0, (b0 + b1 - 1) / 2.0
    step = (bot - top) / 6
    yp, yv = [], []
    for i in range(7):
        t = top + i * step
        near = [c for c in yc if abs(c - t) <= 0.04 * step]
        if near:
            yp.append(float(np.mean([c for c in near if abs(c - min(near, key=lambda c: abs(c - t))) <= 3])))
            yv.append(30.0 - 5 * i)
    if len(yp) < 4:
        raise RuntimeError(f"too few y ticks ({yc})")
    xa, xb, xm = _fit(xp, xv)
    ya, yb, ym = _fit(yp, yv)
    return dict(ink=ink, frame=(l0, l1, r0, r1, t0, t1, b0, b1), xa=xa, xb=xb, xm=xm, ya=ya, yb=yb, ym=ym,
                nyt=len(yp))


def _inside(cal):
    ink = cal["ink"]
    l0, l1, r0, r1, t0, t1, b0, b1 = cal["frame"]
    m = np.zeros_like(ink)
    m[t1 + 4: b0 - 4, l1 + 4: r0 - 4] = ink[t1 + 4: b0 - 4, l1 + 4: r0 - 4]
    return m


def _markers_mask(cal):
    filled = ndimage.binary_fill_holes(_inside(cal))
    return ndimage.binary_opening(filled, structure=np.ones((OPEN, OPEN), bool))


def _template(kind, w, h):
    yy, xx = np.mgrid[0:h, 0:w]
    if kind == "square":
        return np.ones((h, w), bool)
    if kind == "disc":
        return ((xx - (w - 1) / 2) / (w / 2)) ** 2 + ((yy - (h - 1) / 2) / (h / 2)) ** 2 <= 1
    # upward triangle: apex at the top centre, base along the bottom
    half = (yy + 1) / h * (w / 2)
    return np.abs(xx - (w - 1) / 2) <= half


def read_markers(image, at):
    cal = calibrate(image)
    op = _markers_mask(cal)
    lab, n = ndimage.label(op)
    objs = ndimage.find_objects(lab)
    singles, multi = [], []
    for k, sl in enumerate(objs):
        h, w = sl[0].stop - sl[0].start, sl[1].stop - sl[1].start
        m = lab[sl] == k + 1
        if h < 35 or w < 35:
            continue  # a dash or two (about 12 px thick) that survived the opening
        if h <= 75 and w <= 75:
            fill = m.sum() / float(h * w)
            top = m[: max(h // 4, 1)].sum(axis=1).mean()
            bot = m[-max(h // 4, 1):].sum(axis=1).mean()
            kind = "square" if fill >= 0.9 else ("triangle" if top < 0.6 * bot else "disc")
            singles.append(dict(c=(sl[1].start + sl[1].stop - 1) / 2.0, r=(sl[0].start + sl[0].stop - 1) / 2.0,
                                kind=kind, w=w, h=h))
        else:
            multi.append((sl, m))
    temps = {}
    for kind in ("square", "disc", "triangle"):
        ws = [s["w"] for s in singles if s["kind"] == kind]
        hs = [s["h"] for s in singles if s["kind"] == kind]
        if ws:
            temps[kind] = _template(kind, int(np.median(ws)), int(np.median(hs)))
    pts = [dict(c=s["c"], r=s["r"], note=f"separate {s['kind']}", tol=3.0) for s in singles]
    for sl, m in multi:
        pad = 40
        blob = np.pad(m, pad)
        unc = blob.copy()
        placed = []
        while True:
            best = None
            for kind, t in temps.items():
                tf = t.astype(float)
                cover = ndimage.correlate(unc.astype(float), tf, mode="constant", origin=0)
                inside = ndimage.correlate(blob.astype(float), tf, mode="constant", origin=0)
                score = cover - 2 * (tf.sum() - inside)
                i = np.unravel_index(np.argmax(score), score.shape)
                if best is None or score[i] > best[0]:
                    best = (score[i], kind, i, cover[i] / tf.sum())
            gain, kind, (rc, cc), frac = best
            if frac < ACCEPT or unc.sum() < LEFT * min(t.sum() for t in temps.values()) or len(placed) >= 6:
                break
            t = temps[kind]
            h, w = t.shape
            r0 = rc - h // 2
            c0 = cc - w // 2
            sub = unc[max(r0, 0): r0 + h, max(c0, 0): c0 + w]
            tt = t[max(-r0, 0): max(-r0, 0) + sub.shape[0], max(-c0, 0): max(-c0, 0) + sub.shape[1]]
            sub[tt] = False
            # centre of the template as placed (correlate centres the kernel at index size//2)
            placed.append((r0 + (h - 1) / 2.0 - pad + sl[0].start, c0 + (w - 1) / 2.0 - pad + sl[1].start, kind,
                           frac))
        for r, c, kind, frac in placed:
            pts.append(dict(c=c, r=r, tol=8.0,
                            note=f"{kind} from a blob of {len(placed)} overlapping markers (template fit, "
                                 f"{100 * frac:.0f}% newly covered)"))
    out = []
    for p in pts:
        x = cal["xa"] + cal["xb"] * p["c"]
        y = cal["ya"] + cal["yb"] * p["r"]
        ty = p["tol"] + cal["ym"]
        lo, hi = sorted((cal["ya"] + cal["yb"] * (p["r"] + ty), cal["ya"] + cal["yb"] * (p["r"] - ty)))
        out.append({"x": x, "y": y, "lo": lo, "hi": hi, "px": [p["c"], p["r"]],
                    "note": f"{p['note']}; x ±{abs(cal['xb']) * (p['tol'] + cal['xm']):.2f}; "
                            f"misfit x {cal['xm']:.2f} px, y {cal['ym']:.2f} px ({cal['nyt']} y ticks)"})
    out.sort(key=lambda d: (d["x"], d["y"]))
    for d in out:
        d["note"] += f"; {len(out)} markers in all"
    return out


def read_line(image, at):
    cal = calibrate(image)
    ins = _inside(cal)
    mk = ndimage.binary_dilation(_markers_mask(cal), iterations=6)
    rest = ins & ~mk
    lab, n = ndimage.label(rest)
    pieces = []
    for k, sl in enumerate(ndimage.find_objects(lab)):
        h, w = sl[0].stop - sl[0].start, sl[1].stop - sl[1].start
        if h <= 20 and 10 <= w <= 70:
            rr, cc = np.nonzero(lab[sl] == k + 1)
            pieces.append((cc.mean() + sl[1].start, rr.mean() + sl[0].start))
    P = np.array(pieces)
    keep = np.ones(len(P), bool)
    for _ in range(3):
        b, a = np.polyfit(P[keep, 0], P[keep, 1], 1)
        keep = np.abs(P[:, 1] - (a + b * P[:, 0])) <= 15
    P = P[keep]
    out = []
    for x in at:
        col = (x - cal["xa"]) / cal["xb"]
        near = P[np.abs(P[:, 0] - col) <= 150]
        if len(near) < 3:
            out.append({"x": x, "y": None, "note": f"fewer than 3 dashes within 150 px ({len(near)})"})
            continue
        b, a = np.polyfit(near[:, 0], near[:, 1], 1)
        row = a + b * col
        sc = float(np.std(near[:, 1] - (a + b * near[:, 0])))
        tol = 2 + 2 * sc + cal["ym"]
        y = cal["ya"] + cal["yb"] * row
        lo, hi = sorted((cal["ya"] + cal["yb"] * (row + tol), cal["ya"] + cal["yb"] * (row - tol)))
        out.append({"x": x, "y": y, "lo": lo, "hi": hi, "px": [col, row],
                    "note": f"{len(near)} dashes within 150 px, scatter {sc:.1f} px; {len(P)} dashes in all; "
                            f"misfit y {cal['ym']:.2f} px"})
    return out
