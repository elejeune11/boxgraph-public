"""Fig. 20 (p. 35), lower half: tracings from an actual nerve at 9 degC. Left, on one time axis (0 to 12
msec), the response to a first shock and five responses to a second shock; right, on its own axes, the
response to the strong shock in the resting state.

Everything is found in the crop; the only numbers typed in are the printed axis labels and, for each
trace, where to pick it up and where to leave it (LEGS, in axis units, chosen by eye on the crop).

Axes. An ordinate is a connected piece of ink of its own (stroke and marks), its 12 marks being 0, 10 ...
110 mV. The time axis is followed from its free left end, and its marks stand on it. The drawing is
turned a little on the page (the time axes fall to the right, the ordinates lean), so a position is taken in
the oblique frame: time where a line through the point, parallel to the ordinate, meets the time axis;
-V as the height above the time axis along that line, on the scale of the ordinate's marks.

Traces. Near-vertical strokes cannot be read by columns, so a trace is followed as the least-cost way
through the ink between its way points (cheap in the middle of the line), and at every third pixel the line is
cut at right angles to its direction and the middle of the cut taken. Where the cut is much wider than the line
(a crossing, or a neighbour that touches) nothing is read. At a tight turn above 30 mV,
where no other line is near, the line is cut upright instead. A pointed trough, where the two strokes merge, ends
a leg and is not read.

Interval (95%): in each direction a quarter of the line's thickness + 1 px for the middle of the line, plus
the misfit of that axis' marks; the part along time is multiplied by the local slope.
"""
import importlib.util
import os

import numpy as np
from scipy import ndimage as ndi
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import dijkstra

_d = os.path.dirname(os.path.abspath(__file__))
_s = importlib.util.spec_from_file_location("_hh", os.path.join(_d, "_hh.py"))
H = importlib.util.module_from_spec(_s)
_s.loader.exec_module(H)

MV = [10.0 * k for k in range(12)]

# trace: (panel, [way points (t, mV) of a leg, ...])
LEGS = {
    "first": ("left", [[(0.02, 12), (1.05, 98), (2.0, 30), (2.7, -8), (5.0, -11)]]),
    "s1": ("left", [[(3.46, 122), (3.75, 30), (4.4, -8), (5.0, -10)]]),
    "s2": ("left", [[(4.28, 122), (4.7, 30), (5.5, -4), (6.4, -8)]]),
    "s3": ("left", [[(4.63, 122), (5.1, 38), (5.67, 66), (6.3, 30), (6.9, -5), (7.2, -7)]]),
    "s4": ("left", [[(5.7, 122), (6.0, 66)], [(6.1, 66), (6.35, 87), (7.2, 30), (7.9, -4), (9.5, -8), (10.8, -8)]]),
    "s5": ("left", [[(8.76, 113), (9.0, 78)], [(9.07, 78), (9.25, 92), (10.1, 40), (10.9, -5), (12.8, -8)]]),
    "control": ("right", [[(0.17, 85), (0.32, 102), (1.0, 50), (1.8, -8), (3.3, -9)]]),
}


def _runs(v):
    d = np.flatnonzero(np.diff(np.concatenate(([0], np.asarray(v).astype(np.int8), [0]))))
    return [(int(a), int(b) - 1) for a, b in zip(d[0::2], d[1::2])]


def _ordinate(piece, side):
    """Lean (columns per row) and scale (px along the stroke per mV) of an ordinate."""
    r0, c0, m = piece
    rows = np.arange(m.shape[0])
    width = np.array([m[r].sum() for r in rows])
    thick = float(np.median(width))
    marks = [(a + b + 1) / 2 + r0 for a, b in _runs(width >= 1.8 * thick) if b - a >= 5]
    if len(marks) != 12:
        raise ValueError(f"{side} ordinate: expected 12 marks, found {marks}")
    plain = np.abs(width - thick) <= 3
    ctr = np.array([np.nonzero(m[r])[0].mean() + 0.5 + c0 if plain[r] else np.nan for r in rows])
    lean, base = np.polyfit(rows[plain] + 0.5 + r0, ctr[plain], 1)
    lab = np.array(MV[::-1])
    b, a = np.polyfit(lab, marks, 1)
    return dict(lean=float(lean), base=float(base), ppu=float(-b), zero=float(a), mis=float(np.max(np.abs(np.array(marks) - (a + b * lab)))))


def _time_axis(ink, start, stop, labels, max_gap=90):
    """The axis line followed from its free left end, and its marks."""
    c0, row = start
    cols, rows, half = [], [], []
    first = [r for r in _runs(ink[:, c0 + 15]) if abs((r[0] + r[1]) / 2 - row) < 30][0]
    thick = first[1] - first[0] + 1
    pred = (first[0] + first[1] + 1) / 2
    for c in range(c0 + 15, stop):
        if len(cols) > 60:
            k = np.polyfit(cols[-600:], rows[-600:], 1)
            pred = float(np.polyval(k, c))
            if c - cols[-1] > max_gap:
                break
        for a, b in _runs(ink[int(pred) - 60:int(pred) + 60, c]):
            mid = (a + b + 1) / 2 + int(pred) - 60
            if abs(mid - pred) <= 4 and b - a + 1 <= 1.35 * thick:
                cols.append(c)
                rows.append(mid)
                half.append((b - a + 1) / 2)
    tilt, r00 = np.polyfit(cols, rows, 1)
    res = np.abs(np.array(rows) - (r00 + tilt * np.array(cols)))
    h = float(np.median(half))
    cand = []
    probe = [ink[int(round(r00 + tilt * c - h - 14)), c] and ink[int(round(r00 + tilt * c - h - 8)), c]
             for c in range(c0, stop)]
    for a, b in _runs(probe):
        if 8 <= b - a + 1 <= 30:
            cand.append((a + b + 1) / 2 + c0)
    return dict(tilt=float(tilt), r00=float(r00), cand=cand, labels=labels, line_mis=float(np.quantile(res, 0.95)),
                half=h, last=cols[-1])


def _fit_time(ax, k0):
    """Match the marks to their labels; positions carried down the lean to the axis line."""
    pos = [c for c in ax["cand"]]
    best = H._subset(pos, ax["labels"])
    b, a = np.polyfit(ax["labels"], best, 1)
    ax.update(marks=best, t0=float(a), ppt=float(b),
              mis=float(np.max(np.abs(np.array(best) - (a + b * np.array(ax["labels"]))))), lean=k0)


def geometry(image):
    ink = H.ink_mask(image)
    lab, _ = ndi.label(ink, np.ones((3, 3)))
    tall, wide = [], []
    for j, (r, c) in enumerate(ndi.find_objects(lab), start=1):
        hh, ww = r.stop - r.start, c.stop - c.start
        if hh < 1200:
            continue
        m = lab[r, c] == j
        (tall if ww < 200 else wide).append((c.start, r.start, m))
    tall.sort(key=lambda p: p[0])
    wide.sort(key=lambda p: p[0])
    if len(tall) != 2 or len(wide) != 2:
        raise ValueError(f"expected two ordinates and two groups of traces, found {len(tall)} and {len(wide)}")
    out = {"ink": ink}
    for name, o, w, labels in (("left", tall[0], wide[0], [0, 1, 2, 3, 5, 6, 7, 8, 9, 10, 11, 12]),
                               ("right", tall[1], wide[1], [0, 1, 2])):
        c0, r0, m = o
        y = _ordinate((r0, c0, m), name)
        wc, wr, wm = w
        only = np.zeros_like(ink)
        only[wr:wr + wm.shape[0], wc:wc + wm.shape[1]] = wm
        row = float(np.nonzero(wm[:, 5])[0].mean() + wr)
        ax = _time_axis(only, (wc, row), wc + wm.shape[1] - 5, labels)
        _fit_time(ax, y["lean"])
        out[name] = dict(y=y, x=ax, ink=only)
    return out


def to_axis(p, c, r):
    ax, y = p["x"], p["y"]
    k = y["lean"]
    # c0 + k (r - R(c0)) = c, R(c0) = r00 + tilt c0
    foot = (c - k * (r - ax["r00"])) / (1 - k * ax["tilt"])
    base = ax["r00"] + ax["tilt"] * foot
    return (foot - ax["t0"]) / ax["ppt"], (base - r) / y["ppu"]


def to_px(p, t, v):
    ax, y = p["x"], p["y"]
    foot = ax["t0"] + ax["ppt"] * t
    r = ax["r00"] + ax["tilt"] * foot - v * y["ppu"]
    return foot + y["lean"] * (r - ax["r00"] - ax["tilt"] * foot), r


def _nearest(ink, q, reach=45):
    c, r = int(q[0]), int(q[1])
    r0, c0 = max(0, r - reach), max(0, c - reach)
    a, b = np.nonzero(ink[r0:r + reach + 1, c0:c + reach + 1])
    if not len(a):
        raise ValueError(f"no ink near {q}")
    i = int(((a + r0 - r) ** 2 + (b + c0 - c) ** 2).argmin())
    return int(a[i] + r0), int(b[i] + c0)


def _path(p, a, b):
    """Least-cost way through the ink from a to b (row, column): cheap in the middle of the line."""
    if "graph" not in p:
        ink = p["ink"]
        depth = ndi.distance_transform_edt(ink)
        idx = -np.ones(ink.shape, int)
        rr, cc = np.nonzero(ink)
        idx[rr, cc] = np.arange(len(rr))
        cost = 1 / np.minimum(depth[rr, cc], 9.0) ** 2
        ii, jj, ww = [], [], []
        for dr, dc in ((0, 1), (1, 0), (1, 1), (1, -1)):
            r2, c2 = rr + dr, cc + dc
            ok = (r2 < ink.shape[0]) & (c2 < ink.shape[1]) & (c2 >= 0)
            i = np.flatnonzero(ok)
            j = idx[r2[ok], c2[ok]]
            i, j = i[j >= 0], j[j >= 0]
            ii.append(i)
            jj.append(j)
            ww.append((cost[i] + cost[j]) / 2 * np.hypot(dr, dc))
        n = len(rr)
        p["graph"] = (csr_matrix((np.concatenate(ww), (np.concatenate(ii), np.concatenate(jj))), (n, n)), idx, rr, cc)
    gr, idx, rr, cc = p["graph"]
    _, pre = dijkstra(gr, directed=False, indices=idx[a], return_predecessors=True)
    k, out = idx[b], []
    while k >= 0:
        out.append((cc[k] + 0.5, rr[k] + 0.5))
        k = pre[k]
    return out[::-1]


def _cut(ink, q, n, reach=40):
    """The ink run across the line through q: offset of its middle and its width, in px."""
    s = np.arange(-reach, reach + 0.25, 0.5)
    r0, c0 = max(0, int(q[1]) - reach - 3), max(0, int(q[0]) - reach - 3)
    patch = ink[r0:r0 + 2 * reach + 7, c0:c0 + 2 * reach + 7].astype(np.float32)
    v = ndi.map_coordinates(patch, [q[1] - 0.5 - r0 + s * n[1], q[0] - 0.5 - c0 + s * n[0]], order=1) > 0.5
    runs = [((s[a] + s[b]) / 2, s[b] - s[a] + 0.5) for a, b in _runs(v)]
    return min(runs, key=lambda x: max(0.0, abs(x[0]) - x[1] / 2)) if runs else (0.0, 99.0)


def follow(p, way):
    px = [_nearest(p["ink"], to_px(p, *w)) for w in way]
    pts = [_path(p, px[0], px[1])]
    for a, b in zip(px[1:-1], px[2:]):
        pts.append(_path(p, a, b)[1:])
    q = np.array([x for part in pts for x in part])
    q = ndi.gaussian_filter1d(q, 5, axis=0, mode="nearest")[::3]
    for turn in range(3):                       # centred three times, the direction taken anew each time
        tan = np.gradient(ndi.gaussian_filter1d(q, 2, axis=0, mode="nearest"), axis=0)
        tan /= np.hypot(tan[:, 0], tan[:, 1])[:, None]
        normal = np.stack([-tan[:, 1], tan[:, 0]], axis=1)
        cuts = np.array([_cut(p["ink"], q[k], normal[k]) for k in range(len(q))])
        thick = float(np.median(cuts[:, 1]))
        clean = (cuts[:, 1] <= 1.35 * thick) & (np.abs(cuts[:, 0]) <= 8)
        q = q + np.where(clean, cuts[:, 0], 0.0)[:, None] * normal
        if turn < 2:
            q = ndi.gaussian_filter1d(q, 1, axis=0, mode="nearest")
    clean[:4] = clean[-4:] = False              # the round ends of the strokes
    return q, clean, thick


def trace(image, name, g=None):
    g = g or geometry(image)
    panel, legs = LEGS[name]
    p = g[panel]
    out = []
    for way in legs:
        mid, clean, thick = follow(p, way)
        t, v = to_axis(p, mid[:, 0], mid[:, 1])
        out.append(dict(t=t, v=v, c=mid[:, 0], r=mid[:, 1], clean=clean, thick=thick))
    return p, out


def curve(image, at, name, g=None):
    p, legs = trace(image, name, g)
    ax, y = p["x"], p["y"]
    out = []
    for xv in at:
        xv = float(xv)
        rec = None
        for L in legs:
            t, v, ok = L["t"], L["v"], L["clean"]
            i = np.flatnonzero((t[:-1] <= xv) != (t[1:] <= xv))
            if not len(i):
                continue
            if i[-1] - i[0] > 12:
                rec = {"x": xv, "y": None, "note": "the line stands upright here: no single value at this time"}
                break
            i = int(i[len(i) // 2])
            a, b = max(0, i - 4), min(len(t), i + 6)
            if not ok[a:b].all() and v[i] > 30 and 6 <= i < len(t) - 6:
                # a tight turn (a peak or a rounded trough): cut upright instead of across the line
                q = np.array([(L["c"][i] + L["c"][i + 1]) / 2, (L["r"][i] + L["r"][i + 1]) / 2])
                off, w = _cut(p["ink"], q, np.array([y["lean"], 1.0]))
                if w <= 1.7 * L["thick"] and abs(off) <= w / 2:
                    val = float(to_axis(p, q[0] + off * y["lean"], q[1] + off)[1])
                    col, row = to_px(p, xv, val)
                    h = w / 2 + 1 + y["mis"] + ax["line_mis"]
                    rec = {"x": xv, "y": val, "lo": val - h / y["ppu"], "hi": val + h / y["ppu"],
                           "px": [float(col), float(row)], "px_lo": float(row - h), "px_hi": float(row + h),
                           "note": "at a tight turn of the line: the middle of the upright cut, interval its half-height"}
                    break
            if not ok[a:b].all():
                rec = {"x": xv, "y": None, "note": "the line crosses or touches another line here"}
                break
            f = (xv - t[i]) / (t[i + 1] - t[i])
            val = float(v[i] + f * (v[i + 1] - v[i]))
            col, row = to_px(p, xv, val)
            w = np.stack([L["c"][a:b], L["r"][a:b]], axis=1)
            w = np.linalg.svd(w - w.mean(axis=0))[2][0]                    # direction of the line here
            (t1, v1), (t2, v2) = to_axis(p, col, row), to_axis(p, col + w[0], row + w[1])
            slope = abs((v2 - v1) / (t2 - t1)) if abs(t2 - t1) > 1e-6 else np.inf      # mV per msec
            if slope > 700:
                rec = {"x": xv, "y": None, "note": "the line stands upright here: no single value at this time"}
                break
            centre = L["thick"] / 4 + 1
            e = (centre + y["mis"] + ax["line_mis"]) / y["ppu"] + slope * (centre + ax["mis"]) / ax["ppt"]
            rec = {"x": xv, "y": val, "lo": val - e, "hi": val + e, "px": [float(col), float(row)],
                   "px_lo": float(row - e * y["ppu"]), "px_hi": float(row + e * y["ppu"]), "note": ""}
            break
        out.append(rec or {"x": xv, "y": None, "note": "outside the stretches followed"})
    return out
