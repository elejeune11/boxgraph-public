# Reading fig8a_blue014: Fig. 8A, the blue curve starting at 0.14 and rising to 0.53
CFG = {'x': {'labels': ['0.1', '1', '10', '100', '1000'], 'log': True}, 'y': {'labels': ['0', '0.1', '0.2', '0.3', '0.4', '0.5', '0.6', '0.7', '0.8', '0.9']}, 'color': [60, 75, 170], 'tol': 70, 'follow': 'snap', 'near': [0.136, 0.133, 0.157, 0.245, 0.378, 0.495, 0.525], 'inset': -14, 'seed': [1, 1]}

# ---- shared reading code (the same in every reading of this record; only CFG above differs) ----
# Calibration: the plot box is the frame of long dark lines; the tick marks are the short dark
# marks drawn inward from the box, which MATLAB mirrors on the opposite side (a mark counts only
# where it is on both sides, so curves touching the frame are not taken for ticks). The labelled
# ticks (and the box edges, where the figure puts its end labels) are matched in order to the
# printed labels in CFG and fitted with a straight line (in log10 for a log axis); for a log axis
# the short (minor) ticks are placed at 2..9 times their decade and fitted too. The curve is
# followed in its colour from a seed with boxgraph.digitize.trace.
import math

import numpy as np

from boxgraph.digitize import color_mask, trace


def _groups(idx, gap=1):
    out = []
    for i in idx:
        if out and i - out[-1][-1] <= gap:
            out[-1].append(i)
        else:
            out.append([i])
    return out


def _dark(img):
    g = img.astype(float).mean(axis=2)
    sat = img.max(axis=2).astype(float) - img.min(axis=2).astype(float)
    return (g < 120) & (sat < 70)


def _box(dark):
    H, W = dark.shape
    rows = _groups(list(np.nonzero(dark.sum(axis=1) > CFG.get("frame_frac", 0.5) * W)[0]))
    cols = _groups(list(np.nonzero(dark.sum(axis=0) > CFG.get("frame_frac", 0.5) * H)[0]))
    top, bot = rows[0], rows[-1]
    lef, rig = cols[0], cols[-1]
    return dict(top=(top[0], top[-1]), bot=(bot[0], bot[-1]), left=(lef[0], lef[-1]), right=(rig[0], rig[-1]))


def _pair(a, b, L):
    """Length of a tick seen on both sides; where a curve runs into the frame on one side
    (a run as long as the search), the other side's tick is taken alone."""
    if a >= L and b < L:
        return b
    if b >= L and a < L:
        return a
    return min(a, b)


def _ticks(ink, box, axis):
    """Tick marks along an axis: (pixel centre, length) of marks present on both sides of the box.
    `ink` is dark or coloured: a curve drawn over a tick on one side still lets it count; a curve
    running along the axis gives a run longer than any tick and is not taken."""
    dark = ink
    L = CFG.get("tick_search", 40)
    out = []
    if axis == "x":
        a0, a1 = box["left"][1] + 3, box["right"][0] - 3
        r_in_bot = box["bot"][0] - 1
        r_in_top = box["top"][1] + 1
        lens = []
        for c in range(a0, a1):
            lb = 0
            while lb < L and dark[r_in_bot - lb, c]:
                lb += 1
            lt = 0
            while lt < L and dark[r_in_top + lt, c]:
                lt += 1
            lens.append(_pair(lb, lt, L))
    else:
        a0, a1 = box["top"][1] + 3, box["bot"][0] - 3
        c_in_l = box["left"][1] + 1
        c_in_r = box["right"][0] - 1
        lens = []
        for r in range(a0, a1):
            ll = 0
            while ll < L and dark[r, c_in_l + ll]:
                ll += 1
            lr = 0
            while lr < L and dark[r, c_in_r - lr]:
                lr += 1
            lens.append(_pair(ll, lr, L))
    lens = np.array(lens)
    minlen = CFG.get("tick_min", 6)
    for grp in _groups(list(np.nonzero((lens >= minlen) & (lens < L))[0])):
        if len(grp) > CFG.get("tick_maxw", 14):
            continue
        out.append((a0 + (grp[0] + grp[-1]) / 2.0 + 0.5, float(lens[grp].max())))
    return out


def _ink(img):
    g = img.astype(float).mean(axis=2)
    return g < 150


def _calibrate(img, box, axis):
    spec = CFG[axis]
    ticks = _ticks(_ink(img), box, axis)
    if axis == "x":
        e0, e1 = (box["left"][0] + box["left"][1]) / 2 + 0.5, (box["right"][0] + box["right"][1]) / 2 + 0.5
    else:
        e0, e1 = (box["bot"][0] + box["bot"][1]) / 2 + 0.5, (box["top"][0] + box["top"][1]) / 2 + 0.5
    lab = [float(v) for v in spec["labels"]]
    log = spec.get("log", False)
    vals = [math.log10(v) for v in lab] if log else lab
    near = CFG.get("edge_gap", 20)  # a mark this close to the frame is a curve meeting it, not a tick
    ticks = [t for t in ticks if abs(t[0] - e0) > near and abs(t[0] - e1) > near and t[1] <= CFG.get("tick_max", 30)]
    longest = max([t[1] for t in ticks], default=0)
    if spec.get("tick_values"):
        # an axis with a single label: every tick inside the frame is matched, in order, to the
        # values the log scale puts there (the labelled one is the long tick)
        tv = [float(v) for v in spec["tick_values"]]
        P = sorted([t[0] for t in ticks], reverse=(axis == "x"))  # in the listed order: top to bottom, right to left
        if len(P) != len(tv):
            raise ValueError(f"{axis}: {len(P)} ticks found {P}, {len(tv)} tick values")
        V = [math.log10(v) for v in tv]
        b, a = np.polyfit(V, P, 1)
        res = np.array(P) - (a + b * np.array(V))
        return dict(a=a, b=b, log=True, misfit=max(float(np.sqrt(np.mean(res ** 2))), 0.5),
                    maxres=float(np.abs(res).max()), n=len(P))
    major = [t[0] for t in ticks if t[1] >= spec.get("major_frac", 0.75) * longest]
    minor = [t[0] for t in ticks if t[1] < spec.get("major_frac", 0.75) * longest]
    near = CFG.get("edge_gap", 20)  # a mark this close to the frame is a curve meeting it, not a tick
    major = [p for p in major if abs(p - e0) > near and abs(p - e1) > near]
    minor = [p for p in minor if abs(p - e0) > near and abs(p - e1) > near]
    # the first and last labels are at the frame; each inner label is matched to the long tick
    # nearest to where the frame places it (a tick hidden under a curve is left out)
    P, V = [e0, e1], [vals[0], vals[-1]]
    for v in vals[1:-1]:
        pred = e0 + (v - vals[0]) / (vals[-1] - vals[0]) * (e1 - e0)
        cand = [p for p in major if abs(p - pred) < CFG.get("match_px", 15)]
        if cand:
            P.append(min(cand, key=lambda p: abs(p - pred)))
            V.append(v)
    if len(P) < 3:
        raise ValueError(f"{axis}: no labelled tick found inside the frame")
    merged = [p for _, p in sorted(zip(V, P))]
    vals = sorted(V)
    if log and spec.get("use_minor", True):
        for p in minor:  # place a minor tick at k x its decade
            i = int(np.searchsorted(np.array(merged) * (1 if axis == "x" else -1), p * (1 if axis == "x" else -1)))
            if 0 < i < len(merged):
                lo, hi = merged[i - 1], merged[i]
                frac = (p - lo) / (hi - lo)
                k = round(10 ** (vals[i - 1] + frac * (vals[i] - vals[i - 1]) - vals[i - 1]))
                if 2 <= k <= 9 and vals[i] - vals[i - 1] == 1:
                    P.append(p)
                    V.append(vals[i - 1] + math.log10(k))
    b, a = np.polyfit(V, P, 1)
    res = np.array(P) - (a + b * np.array(V))
    nl = len(merged)  # the labelled ticks come first in P; a minor tick off the fit is a curve, not a tick
    keep = [i for i in range(len(P)) if i < nl or abs(res[i]) <= 3.0]
    if len(keep) < len(P):
        P, V = [P[i] for i in keep], [V[i] for i in keep]
        b, a = np.polyfit(V, P, 1)
        res = np.array(P) - (a + b * np.array(V))
    return dict(a=a, b=b, log=log, misfit=max(float(np.sqrt(np.mean(res ** 2))), 0.5), maxres=float(np.abs(res).max()),
                n=len(P))


def _to_px(cal, v):
    return cal["a"] + cal["b"] * (math.log10(v) if cal["log"] else v)


def _to_val(cal, p):
    u = (p - cal["a"]) / cal["b"]
    return 10 ** u if cal["log"] else u


def _fill_small(m):
    """Fill holes no bigger than a marker's inside (not the regions closed off by crossing curves)."""
    from scipy import ndimage

    holes = ndimage.binary_fill_holes(m) & ~m
    lab, n = ndimage.label(holes)
    if n:
        sizes = ndimage.sum(holes, lab, range(1, n + 1))
        small = np.isin(lab, 1 + np.nonzero(sizes <= CFG.get("max_hole", 400))[0])
        m = m | small
    return m


def _blobs(mask):
    """Marker cores: what is left of the colour's pixels (holes filled) after opening with a disk
    wider than the line. Returns (column, row, half-height, area) per blob."""
    from scipy import ndimage

    r = CFG.get("open_r", 5)
    yy, xx = np.mgrid[-r:r + 1, -r:r + 1]
    disk = (xx ** 2 + yy ** 2) <= r * r
    filled = _fill_small(ndimage.binary_closing(mask, iterations=CFG.get("close", 2)))
    cores = ndimage.binary_opening(filled, structure=disk)
    lab, n = ndimage.label(cores)
    out = []
    for i in range(1, n + 1):
        ys, xs = np.nonzero(lab == i)
        if len(ys) >= CFG.get("min_area", 60):
            out.append((xs.mean(), ys.mean(), (ys.max() - ys.min() + 1) / 2, len(ys), (xs.max() - xs.min() + 1) / 2))
    return out


def _coverage(mask, p, q, skip):
    """Fraction of the straight segment p-q (leaving out `skip` px at each end, where the markers
    are) that lies on the colour's pixels (within 2 px)."""
    (x0, y0), (x1, y1) = p, q
    L = math.hypot(x1 - x0, y1 - y0)
    if L <= 2 * skip + 4:
        return 1.0
    n, hit = 0, 0
    for t in np.linspace(skip / L, 1 - skip / L, 60):
        x, y = x0 + t * (x1 - x0), y0 + t * (y1 - y0)
        r, c = int(round(y)), int(round(x))
        n += 1
        if mask[max(r - 2, 0):r + 3, max(c - 2, 0):c + 3].any():
            hit += 1
    return hit / n


def _snap(mask, at, cx, cy, calnote):
    """Markers at fixed x positions, the curve named by CFG['near']: a rough value at each x that
    only says which of the markers in that column belongs to the curve. The value read is the
    centroid of the marker core nearest to it (two overlapping markers: the merged blob's end)."""
    from scipy import ndimage

    r = CFG.get("open_r", 5)
    yy, xx = np.mgrid[-r:r + 1, -r:r + 1]
    disk = (xx ** 2 + yy ** 2) <= r * r
    cores = ndimage.binary_opening(_fill_small(ndimage.binary_closing(mask, iterations=CFG.get("close", 2))),
                                   structure=disk)
    raw = _blobs(mask)
    med_h = float(np.median([b[2] for b in raw])) if raw else 12.0
    w = CFG.get("col_tol", 10)  # half-width of the window at the marker column
    out = []
    for xv, guess in zip(at, CFG["near"]):
        pc = _to_px(cx, float(xv))
        if guess is None:
            out.append({"x": xv, "y": None, "note": "not read: the marker is hidden or cannot be told apart"})
            continue
        pg = _to_px(cy, float(guess))
        c0 = int(round(pc))
        win = cores[:, max(c0 - w, 0):c0 + w + 1]
        lab, n = ndimage.label(win.any(axis=1)[:, None])
        cands = []
        for i in range(1, n + 1):
            rows = np.nonzero(lab[:, 0] == i)[0]
            sub = win[rows[0]:rows[-1] + 1]
            ys, xs = np.nonzero(sub)
            top, bot = rows[0], rows[-1]
            hh = (bot - top + 1) / 2
            ccol = max(c0 - w, 0) + xs.mean()
            if hh > 1.5 * med_h:
                # overlapping markers: the top and bottom markers are at the ends; a marker in the
                # middle is somewhere between them (centre, with an interval to both ends)
                a_, b_ = top + med_h, bot - med_h
                if abs(pg - a_) < med_h / 2:
                    cands.append((ccol, a_, med_h / 2))
                elif abs(pg - b_) < med_h / 2:
                    cands.append((ccol, b_, med_h / 2))
                else:
                    cands.append((ccol, (a_ + b_) / 2, (b_ - a_) / 2))
            else:
                # a blob a little taller than one marker holds two that nearly coincide
                cands.append((ccol, top + ys.mean(), max(0.0, hh - med_h)))
        cands = [c for c in cands if abs(c[1] - pg) < CFG.get("snap_px", 40) + c[2]]
        if not cands:
            out.append({"x": xv, "y": None, "note": "no marker of this colour near the curve here"})
            continue
        bc, br, extra = min(cands, key=lambda c: abs(c[1] - pg))
        others = [c for c in cands if c[:2] != (bc, br) and abs(c[1] - br) < 2 * med_h]
        h = 2.0 + 2 * cy["misfit"] + extra + (med_h / 2 if others else 0)
        a, b = _to_val(cy, br + h), _to_val(cy, br - h)
        note = calnote
        if extra > 1 or others:
            note += "; ambiguous: markers of other curves overlap here, interval widened to cover them"
        out.append({"x": _to_val(cx, bc), "y": _to_val(cy, br), "lo": min(a, b), "hi": max(a, b), "px": [bc, br],
                    "px_lo": br - h, "px_hi": br + h, "note": note})
    return out


def _polyline(mask, seed, cx, cy, calnote):
    """Follow a curve drawn as markers joined by straight lines: from the marker nearest the seed,
    step to the marker in the next column of markers (to the right, then to the left) whose joining
    segment is drawn in the curve's colour; where two such segments leave, the one continuing the
    previous direction is taken and the point is marked ambiguous."""
    raw = _blobs(mask)
    if not raw:
        return []
    # markers have one size: drop small blobs (thick spots where lines cross); a blob much taller
    # than a marker is two overlapping markers and stands for both, at its top and bottom
    med_a = float(np.median([b[3] for b in raw]))
    med_h = float(np.median([b[2] for b in raw]))
    med_w = float(np.median([b[4] for b in raw]))
    blobs = []
    for b in raw:
        if b[3] < CFG.get("min_area_frac", 0.5) * med_a or b[4] > 1.4 * med_w:
            continue  # a thick spot where lines cross, or lines running together, not a marker
        if b[2] > 1.5 * med_h:
            top, bot = b[1] - b[2], b[1] + b[2]
            blobs.append((b[0], top + med_h, b[2], 10 ** 9))
            blobs.append((b[0], bot - med_h, b[2], 10 ** 9 + 1))
        else:
            blobs.append(b[:4])
    gap = CFG.get("col_gap", 20)
    cols = []
    for b in sorted(blobs):
        if cols and b[0] - cols[-1][-1][0] < gap:
            cols[-1].append(b)
        else:
            cols.append([b])
    start = min(blobs, key=lambda b: (b[0] - seed[0]) ** 2 + (b[1] - seed[1]) ** 2)
    ci = next(i for i, col in enumerate(cols) if start in col)
    chosen = {ci: (start, False)}
    need = CFG.get("min_cover", 0.85)
    skip = CFG.get("skip", 14)
    for step in (1, -1):
        prev, prevprev, i = start, None, ci + step
        while 0 <= i < len(cols):
            scored = sorted(((_coverage(mask, prev[:2], b[:2], skip), b) for b in cols[i]), key=lambda t: -t[0])
            good = [b for s, b in scored if s >= need]
            if not good:
                break
            amb = False
            if len(good) > 1:
                if prevprev is not None:
                    slope = (prev[1] - prevprev[1]) / (prev[0] - prevprev[0])
                    pred = prev[1] + slope * (good[0][0] - prev[0])
                    good.sort(key=lambda b: abs(b[1] - pred))
                amb = abs(good[0][1] - good[1][1]) > 2 * skip
            chosen[i] = (good[0], amb)
            prevprev, prev, i = prev, good[0], i + step
    out = []
    for i in sorted(chosen):
        (pc, pr, hh, area), amb = chosen[i]
        big = area >= 10 ** 9
        h = 2.0 + 2 * cy["misfit"] + (hh / 2 if big else 0)
        a, b = _to_val(cy, pr + h), _to_val(cy, pr - h)
        note = calnote
        if big:
            note += "; two markers overlap here: the point is the merged blob's end, interval widened"
        if amb:
            note += "; ambiguous: two drawn segments reach this column, took the one continuing the curve"
        out.append({"x": _to_val(cx, pc), "y": _to_val(cy, pr), "lo": min(a, b), "hi": max(a, b),
                    "px": [pc, pr], "px_lo": pr - h, "px_hi": pr + h, "note": note})
    return out


def _component_path(mask, seed):
    """The curve is the connected set of its colour's pixels that holds the seed (gaps of a few
    pixels bridged). Its path is, column by column from the seed outwards, the run nearest the
    previous column's (centre, half-height, ambiguous: more than one run in the column)."""
    from scipy import ndimage

    g = CFG.get("bridge", 2)
    grown = ndimage.binary_dilation(mask, iterations=g) if g else mask
    lab, _ = ndimage.label(grown)
    c0, r0 = int(seed[0]), int(seed[1])
    win = lab[max(r0 - 15, 0):r0 + 16, max(c0 - 15, 0):c0 + 16]
    ids = [i for i in np.unique(win) if i]
    if not ids:
        return mask & False, {}
    # the component nearest the seed
    best = None
    for i in ids:
        ys, xs = np.nonzero(win == i)
        d = np.min((ys - min(r0, 15)) ** 2 + (xs - min(c0, 15)) ** 2)
        if best is None or d < best[0]:
            best = (d, i)
    comp = mask & (lab == best[1])
    path = {}
    cols = np.nonzero(comp.any(axis=0))[0]
    if not len(cols):
        return comp, {}
    start = min(cols, key=lambda c: abs(c - c0))
    for direction in (1, -1):
        prev = r0
        c = start
        while cols[0] <= c <= cols[-1]:
            rows = np.nonzero(comp[:, c])[0]
            if len(rows):
                runs = [(grp[0], grp[-1]) for grp in _groups(list(rows))]
                a, b = min(runs, key=lambda ab: abs((ab[0] + ab[1]) / 2 - prev))
                centre = (a + b) / 2 + 0.5
                path[c] = (centre, (b - a + 1) / 2, len(runs) > 1)
                prev = centre
            c += direction
    return comp, path


def _markers(mask, path, cx, cy, calnote):
    """The plotted points along the traced curve: where the curve's pixels around the path are much
    denser than a bare line (a marker sits there), the centroid of those pixels is the point."""
    from scipy import ndimage

    r = CFG.get("open_r", 5)  # a disk wider than the line but smaller than a marker
    yy, xx = np.mgrid[-r:r + 1, -r:r + 1]
    disk = (xx ** 2 + yy ** 2) <= r * r
    filled = _fill_small(ndimage.binary_closing(mask, iterations=CFG.get("close", 2)))
    cores = ndimage.binary_opening(filled, structure=disk)  # a marker drawn darker inside is a ring in the mask
    lab, n = ndimage.label(cores)
    out = []
    min_area = CFG.get("min_area", 60)
    for i in range(1, n + 1):
        ys, xs = np.nonzero(lab == i)
        if len(ys) < min_area:
            continue
        pr, pc = ys.mean(), xs.mean()
        hh = (ys.max() - ys.min() + 1) / 2
        big = len(ys) > CFG.get("max_area", 1500)
        h = 2.0 + 2 * cy["misfit"] + (hh if big else 0)
        y = _to_val(cy, pr)
        a, b = _to_val(cy, pr + h), _to_val(cy, pr - h)
        note = calnote + f"; marker core of {len(ys)} px"
        if big:
            note += "; ambiguous: markers merged here, interval covers the merged blob"
        out.append({"x": _to_val(cx, pc), "y": y, "lo": min(a, b), "hi": max(a, b), "px": [pc, pr],
                    "px_lo": pr - h, "px_hi": pr + h, "note": note})
    out.sort(key=lambda d: d["x"])
    return out


def read(image, at):
    img = np.asarray(image)[:, :, :3]
    dark = _dark(img)
    box = _box(dark)
    cx, cy = _calibrate(img, box, "x"), _calibrate(img, box, "y")
    if CFG.get("color") == "black":
        mask = color_mask(img, (0, 0, 0))
    else:
        mask = color_mask(img, tuple(CFG["color"]), CFG.get("tol", 90))
    ins = CFG.get("inset", 4)
    keep = np.zeros_like(mask)
    keep[box["top"][1] + ins:box["bot"][0] - ins, box["left"][1] + ins:box["right"][0] - ins] = True
    mask = mask & keep
    sx, sy = CFG["seed"]
    seed = (_to_px(cx, float(sx)), _to_px(cy, float(sy)))
    calnote = (f"x: {cx['n']} ticks, misfit {cx['misfit']:.2f} px (max {cx['maxres']:.2f}); "
               f"y: {cy['n']} ticks, misfit {cy['misfit']:.2f} px (max {cy['maxres']:.2f})")
    if CFG.get("follow") == "polyline":
        return _polyline(mask, seed, cx, cy, calnote)
    if CFG.get("follow") == "snap":
        return _snap(mask, at, cx, cy, calnote)
    if CFG.get("follow", "component") == "component":
        mask, path = _component_path(mask, seed)
    else:
        path = trace(mask, seed, max_gap=CFG.get("max_gap", 6))
    calnote = (f"x: {cx['n']} ticks, misfit {cx['misfit']:.2f} px (max {cx['maxres']:.2f}); "
               f"y: {cy['n']} ticks, misfit {cy['misfit']:.2f} px (max {cy['maxres']:.2f})")
    if CFG.get("markers"):
        return _markers(mask, path, cx, cy, calnote)
    out = []
    for xv in at:
        pc = _to_px(cx, float(xv))
        cands = [c for c in range(int(pc) - CFG.get("search", 3), int(pc) + CFG.get("search", 3) + 1) if c in path]
        if not cands:
            out.append({"x": xv, "y": None, "note": "the traced curve does not reach this x (hidden or outside)"})
            continue
        col = min(cands, key=lambda c: abs(c + 0.5 - pc))
        centre, half, amb = path[col]
        nb = [path[k][0] for k in (col - 2, col + 2) if k in path]
        slope = (nb[-1] - nb[0]) / 4 if len(nb) == 2 else 0.0
        h = half + 1.0 + abs(slope) * (abs(pc - (col + 0.5)) + cx["misfit"]) + 2 * cy["misfit"]
        if amb:
            h *= 1.5
        y = _to_val(cy, centre)
        a, b = _to_val(cy, centre + h), _to_val(cy, centre - h)
        note = calnote + ("; ambiguous: merged with another curve here" if amb else "")
        out.append({"x": xv, "y": y, "lo": min(a, b), "hi": max(a, b), "px": [pc, centre],
                    "px_lo": centre - h, "px_hi": centre + h, "note": note})
    return out
