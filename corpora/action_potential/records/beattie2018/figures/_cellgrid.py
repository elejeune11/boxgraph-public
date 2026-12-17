"""Shared reading code for the per-cell small-multiple panels (Fig. 7B p. 12, Figs. F12-F14
pp. 39-41) and similar single panels. Everything is taken from the rendered crop:

Calibration.
- The frame: rows and columns of dark, unsaturated ink that run over half the crop; an edge value
  sits at the centre of its frame line.
- Ticks point inward on all four sides. A tick is a short dark run that starts at the inner side
  of the bottom (x) or left (y) frame line AND has a partner of similar length at the same place on
  the opposite frame line (top or right); this rejects curves that touch the frame. On a log axis
  only the longest (labelled) ticks are kept when asked.
- The sorted ticks are matched to the printed labels the caller gives (frame edges first and last
  when the caller says so) and each axis is a least-squares line; its worst misfit enters every
  interval.

The curves. The cell's colour is the most common saturated colour in the panel (the other cells
are light grey, the averaged model black). Its mask is every pixel within a colour distance of it.
Both the cell-specific model (bold solid line) and the experiment (dashed line) carry round
markers at the protocol voltages. Markers are found from the distance transform of the mask: the
line's half-width h is the typical ridge value, and the cores of markers are where the distance
exceeds 1.35 h; a core near the requested x column (within a marker radius) is a candidate, and
a core twice as tall as one marker's core is split into two (two overlapping markers).
Which candidate belongs to the solid line is decided from the straight segments joining
candidates at neighbouring x positions: the solid line covers its segment without gaps, the dashed
line with gaps. The solid path is the one with the largest total coverage (dynamic programming);
the dashed line takes the other candidate at each x (or the same one, when only one is seen).
Where the two assignments are nearly equally covered the reading is called ambiguous and both
values get an interval spanning both candidates.
Points on the frame (the first and last voltage, values at the top or bottom edge) have their
markers centred on the frame line, half hidden; there the lines are read as column runs just
inside the frame, and a run touching the frame line is reported between the frame line and the
run's far end.
The averaged model (thin black line) is read as the dark run in the column at x (frame and tick
rows excluded), averaged over 5 columns; where the black line is hidden at that column under the
coloured lines it is reported as not read.
Each interval: half the marker or run height, plus the y calibration misfit, plus one pixel.
"""
import numpy as np
from scipy import ndimage

from boxgraph.digitize import Axis


def _groups(idx, gap=1):
    out, cur = [], []
    for i in list(idx) + [None]:
        if cur and (i is None or i - cur[-1] > gap):
            out.append(cur)
            cur = []
        if i is not None:
            cur.append(i)
    return out


def _black(image):
    a = image.astype(int)
    mx, mn = a.max(axis=2), a.min(axis=2)
    return (mx < 110) & (mx - mn < 50)


def frame(black):
    h, w = black.shape
    rows = np.nonzero(black.sum(axis=1) > 0.5 * w)[0]
    cols = np.nonzero(black.sum(axis=0) > 0.5 * h)[0]
    rg, cg = _groups(rows), _groups(cols)
    return {"top": (rg[0][0], rg[0][-1]), "bot": (rg[-1][0], rg[-1][-1]),
            "left": (cg[0][0], cg[0][-1]), "right": (cg[-1][0], cg[-1][-1])}


def _run_len(black, r, c, dr, dc, lim):
    n = 0
    while n < lim and 0 <= r + dr * n < black.shape[0] and 0 <= c + dc * n < black.shape[1] and black[r + dr * n, c + dc * n]:
        n += 1
    return n


def _ticks(black, fr, axis, longest_only=False):
    th = max(fr["bot"][1] - fr["bot"][0], fr["left"][1] - fr["left"][0]) + 1
    if axis == "x":
        lim = int(0.15 * (fr["bot"][0] - fr["top"][1]))
        span = range(fr["left"][1] + 3, fr["right"][0] - 2)
        a = {c: _run_len(black, fr["bot"][0] - 1, c, -1, 0, lim) for c in span}
        b = {c: _run_len(black, fr["top"][1] + 1, c, 1, 0, lim) for c in span}
    else:
        lim = int(0.15 * (fr["right"][0] - fr["left"][1]))
        span = range(fr["top"][1] + 3, fr["bot"][0] - 2)
        a = {r: _run_len(black, r, fr["left"][1] + 1, 0, 1, lim) for r in span}
        b = {r: _run_len(black, r, fr["right"][0] - 1, 0, -1, lim) for r in span}
    pos = [p for p in span if 6 <= a[p] < lim and 6 <= b[p] < lim]
    out = []
    for g in _groups(sorted(pos)):
        la, lb = max(a[p] for p in g), max(b[p] for p in g)
        if len(g) <= 3 * th and abs(la - lb) <= 0.3 * max(la, lb):
            out.append(((g[0] + g[-1]) / 2.0, la))
    if out:
        med = float(np.median([n for _, n in out]))
        if longest_only:
            longest = max(n for _, n in out)
            out = [(p, n) for p, n in out if n >= 0.75 * longest]
        else:
            out = [(p, n) for p, n in out if n >= 0.4 * med]
    return [p for p, _ in out]


def calibrate(image, x_labels, y_labels, x_edges=True, y_edges=True, x_scale="linear", y_scale="linear",
              y_longest_only=False):
    black = _black(image)
    fr = frame(black)
    xpos = sorted(_ticks(black, fr, "x"))
    ypos = sorted(_ticks(black, fr, "y", y_longest_only), reverse=True)
    if x_edges:
        xpos = [sum(fr["left"]) / 2.0] + xpos + [sum(fr["right"]) / 2.0]
    if y_edges == "bottom":
        ypos = [sum(fr["bot"]) / 2.0] + ypos
    elif y_edges == "top":
        ypos = ypos + [sum(fr["top"]) / 2.0]
    elif y_edges:
        ypos = [sum(fr["bot"]) / 2.0] + ypos + [sum(fr["top"]) / 2.0]
    if len(xpos) != len(x_labels) or len(ypos) != len(y_labels):
        raise ValueError(f"marks found x {len(xpos)} {xpos} vs {len(x_labels)} labels; "
                         f"y {len(ypos)} {ypos} vs {len(y_labels)} labels")
    return Axis(x_scale, list(zip(xpos, x_labels))), Axis(y_scale, list(zip(ypos, y_labels))), fr, black


def _cell_mask(image, fr):
    a = image.astype(float)
    mx, mn = a.max(axis=2), a.min(axis=2)
    sat = (mx - mn) > 90
    inside = np.zeros(sat.shape, bool)
    inside[fr["top"][1] + 1:fr["bot"][0], fr["left"][1] + 1:fr["right"][0]] = True
    px = a[sat & inside]
    q = (px // 32).astype(int)
    keys, counts = np.unique(q[:, 0] * 64 + q[:, 1] * 8 + q[:, 2], axis=0, return_counts=True)
    k = keys[np.argmax(counts)]
    sel = (q[:, 0] * 64 + q[:, 1] * 8 + q[:, 2]) == k
    colour = np.median(px[sel], axis=0)
    d = np.sqrt(((a - colour) ** 2).sum(axis=2))
    return (d < 90) & inside, colour


def _col_runs(mask, col, half=2):
    """Runs of the mask in the columns col-half..col+half: list of (centre, height) of the union."""
    c = int(round(col))
    m = mask[:, max(c - half, 0):c + half + 1].any(axis=1)
    rows = np.nonzero(m)[0]
    return [((g[0] + g[-1]) / 2.0, g[-1] - g[0] + 1, g[0], g[-1]) for g in _groups(rows, gap=2)]


def _markers(mask):
    dt = ndimage.distance_transform_edt(mask)
    mxf = ndimage.maximum_filter(dt, size=3)
    ridge = np.round(dt[(dt == mxf) & (dt >= 3)]).astype(int)
    h = float(np.argmax(np.bincount(ridge))) if ridge.size else 1.0   # the commonest ridge: the line
    core = dt > 1.35 * h
    lab, n = ndimage.label(core)
    blobs = []
    if n:
        sl = ndimage.find_objects(lab)
        for i, s in enumerate(sl):
            rr, cc = np.nonzero(lab[s] == i + 1)
            blobs.append({"r0": s[0].start + rr.min(), "r1": s[0].start + rr.max(),
                          "c": s[1].start + cc.mean(), "r": s[0].start + rr.mean(),
                          "w": cc.max() - cc.min() + 1, "rmax": float(dt[s][lab[s] == i + 1].max())})
    # a single marker's radius: the largest typical blob peak
    peaks = np.round([b["rmax"] for b in blobs]).astype(int)
    R = float(np.argmax(np.bincount(peaks))) if blobs else 3 * h        # the commonest blob peak: a marker
    return core, h, R


def _coverage(mask, p, q, R, h):
    (c0, r0), (c1, r1) = p, q
    L = np.hypot(c1 - c0, r1 - r0)
    if L < 2.5 * R:
        return 1.0
    ts = np.linspace(R * 1.2 / L, 1 - R * 1.2 / L, 60)
    k = 1
    hit = 0
    for t in ts:
        c, r = int(round(c0 + t * (c1 - c0))), int(round(r0 + t * (r1 - r0)))
        if mask[max(r - k, 0):r + k + 1, max(c - k, 0):c + k + 1].any():
            hit += 1
    return hit / len(ts)


def candidates(mask, core, h, R, cols, fr, xa):
    """Per requested column: list of (row, half-height in px, kind)."""
    out = []
    left_in, right_in = fr["left"][1] + 2, fr["right"][0] - 2
    for col in cols:
        cands = []
        if col - R > left_in and col + R < right_in:
            core_r = max(R - 1.35 * h, 1.0)
            c0, c1 = int(round(col - 0.6 * R)), int(round(col + 0.6 * R)) + 1
            rows = np.nonzero(core[:, c0:c1].any(axis=1))[0]
            for grp in _groups(rows, gap=2):
                a, z = grp[0], grp[-1]
                if a <= fr["top"][1] + 1 or z >= fr["bot"][0] - 1:
                    continue
                tall = z - a + 1
                if tall > 2.0 * R:     # two markers, one above the other
                    cands.append((a + core_r, R, "marker"))
                    cands.append((z - core_r, R, "marker"))
                else:                  # one marker (a core drawn out along a steep line widens it)
                    cands.append(((a + z) / 2.0, R + max(tall - 2 * core_r, 0) / 2.0, "marker"))
        if True:
            # column runs: needed where no marker shows (frame points) and for a marker clipped by the
            # frame next to an unclipped one; runs already explained by a marker are skipped
            c = min(max(col, left_in + 3), right_in - 3)
            have = list(cands)
            for centre, ht, a, z in _col_runs(mask, c):
                if any(a - 0.5 * h <= m[0] <= z + 0.5 * h for m in have) or ht < h:
                    continue
                note = "run"
                if a <= fr["top"][1] + 3:       # touches the top frame line
                    lo_row = sum(fr["top"]) / 2.0
                    centre, ht, note = (lo_row + z - h) / 2.0, (z - h - lo_row) + 2 * h, "run at top frame"
                elif z >= fr["bot"][0] - 3:
                    hi_row = sum(fr["bot"]) / 2.0
                    centre, ht, note = (a + h + hi_row) / 2.0, (hi_row - a - h) + 2 * h, "run at bottom frame"
                cands.append((centre, ht / 2.0, note))
        cands = sorted(cands)
        merged = []
        for cnd in cands:
            if merged and abs(cnd[0] - merged[-1][0]) < 0.5 * h:
                continue
            merged.append(cnd)
        out.append(merged)
    return out


def assign(mask, cols, cands, R, h):
    """Dynamic programming: the solid path maximises segment coverage."""
    n = len(cols)
    score = [dict() for _ in range(n)]
    back = [dict() for _ in range(n)]
    for j in range(len(cands[0])):
        score[0][j] = 0.0
    for i in range(1, n):
        if not cands[i]:
            continue
        prev = i - 1
        while prev >= 0 and not cands[prev]:
            prev -= 1
        for j, cj in enumerate(cands[i]):
            best, arg = -1.0, None
            if prev < 0:
                best = 0.0
            for k, ck in score[prev].items() if prev >= 0 else []:
                cov = _coverage(mask, (cols[prev], cands[prev][k][0]), (cols[i], cj[0]), R, h)
                if ck + cov > best:
                    best, arg = ck + cov, (prev, k)
            score[i][j], back[i][j] = best, arg
    last = max(i for i in range(n) if cands[i])
    j = max(score[last], key=score[last].get)
    path = {last: j}
    node = back[last][j]
    while node is not None:
        i, k = node
        path[i] = k
        node = back[i].get(k)
    # local margin of each choice: coverage of solid vs swapped
    return path


def read_cell(image, at, x_labels, y_labels, which, x_edges=True, y_edges=True, y_scale="linear",
              y_longest_only=False):
    xa, ya, fr, black = calibrate(image, x_labels, y_labels, x_edges, y_edges, y_scale=y_scale,
                                  y_longest_only=y_longest_only)
    mis_y = max(ya.residual_px, 0.5)
    note0 = f"x misfit {max(xa.residual_px, 0.5):.1f} px, y misfit {mis_y:.1f} px"
    if which == "black":
        return _read_black(black, at, xa, ya, fr, mis_y, note0)
    mask, colour = _cell_mask(image, fr)
    mask = _fill_ticks(mask, black, fr)
    core, h, R = _markers(mask)
    cols = [xa.to_pixel(x) for x in at]
    cands = candidates(mask, core, h, R, cols, fr, xa)
    path = assign(mask, cols, cands, R, h)
    out = []
    for i, x in enumerate(at):
        cs = cands[i]
        if not cs:
            out.append({"x": x, "y": None, "note": "no pixels of the cell's colour at this column"})
            continue
        js = path.get(i, 0)
        jd = js
        if len(cs) >= 2:
            others = [k for k in range(len(cs)) if k != js]
            # the dashed line's own marker where one shows, else the nearest run
            mk = [k for k in others if cs[k][2] == "marker"]
            jd = min(mk or others, key=lambda k: abs(cs[k][0] - cs[js][0]))
        j = js if which == "solid" else jd
        row, half, kind = cs[j]
        half = max(half, h)
        note = f"{note0}; colour {tuple(int(v) for v in colour)}; {kind}"
        lo_row, hi_row = row - half, row + half
        if len(cs) >= 2:
            # how sure is the solid/dashed split at this x: coverage on both sides with the swap
            margin = _swap_margin(mask, cols, cands, path, i, js, jd, R, h)
            if margin < 0.15:
                lo_row = min(cs[js][0] - cs[js][1], cs[jd][0] - cs[jd][1])
                hi_row = max(cs[js][0] + cs[js][1], cs[jd][0] + cs[jd][1])
                note += f"; solid/dashed split ambiguous here (coverage margin {margin:.2f}): interval spans both"
        elif _apart_near(mask, cols[i], row, R, h, fr):
            # the two lines are separate just beside this x, yet only one marker shows at it: the
            # other line has no marker (no plotted point) here
            if which == "dashed":
                out.append({"x": x, "y": None, "note": note + "; the two lines are apart beside this x but only one shows at it (the dashed line is in a gap): not read"})
                continue
            note += "; one candidate only, the lines apart beside it"
        else:
            note += "; one candidate only: solid and dashed coincide here"
        top_r, bot_r = lo_row - mis_y - 1.0, hi_row + mis_y + 1.0
        y = ya.to_value(row)
        v1, v2 = ya.to_value(top_r), ya.to_value(bot_r)
        out.append({"x": x, "y": float(y), "lo": float(min(v1, v2)), "hi": float(max(v1, v2)),
                    "px": [float(cols[i]), float(row)], "px_lo": float(bot_r), "px_hi": float(top_r), "note": note})
    return out


def _apart_near(mask, col, row, R, h, fr):
    """True when, 1.5 to 6 marker radii either side of col, the colour shows two runs more than
    2h + 2R apart."""
    for d in [k * 0.5 * R for k in range(-12, -2)] + [k * 0.5 * R for k in range(3, 13)]:
        c = col + d
        if c <= fr["left"][1] + 3 or c >= fr["right"][0] - 3:
            continue
        runs = [r for r in _col_runs(mask, c) if r[1] >= h]
        if len(runs) >= 2 and max(r[0] for r in runs) - min(r[0] for r in runs) > 2 * h + 2 * R:
            return True
    return False


def _swap_margin(mask, cols, cands, path, i, js, jd, R, h):
    """Coverage of (solid-solid + dashed-dashed) minus that of the swapped pairing, per neighbour."""
    nb = [k for k in (i - 1, i + 1) if 0 <= k < len(cols) and cands[k]]
    if not nb:
        return 0.0
    tot = 0.0
    for k in nb:
        ks = path.get(k, 0)
        others = [q for q in range(len(cands[k])) if q != ks]
        kd = min(others, key=lambda q: abs(cands[k][q][0] - cands[k][ks][0])) if others else ks
        s_i, d_i = (cols[i], cands[i][js][0]), (cols[i], cands[i][jd][0])
        s_k, d_k = (cols[k], cands[k][ks][0]), (cols[k], cands[k][kd][0])
        same = _coverage(mask, s_i, s_k, R, h) + _coverage(mask, d_i, d_k, R, h)
        swap = _coverage(mask, s_i, d_k, R, h) + _coverage(mask, d_i, s_k, R, h)
        tot += same - swap
    return tot / len(nb)


def _read_black(black, at, xa, ya, fr, mis_y, note0):
    m = black.copy()
    m[: fr["top"][1] + 1] = False
    m[fr["bot"][0]:] = False
    m[:, : fr["left"][1] + 1] = False
    m[:, fr["right"][0]:] = False
    # with the frame removed, the ticks and the label letters are small separate components; the
    # averaged-model line (even where coloured lines break it) is made of long pieces
    lab, n = ndimage.label(m, structure=np.ones((3, 3)))
    keep = np.zeros(n + 1, bool)
    width = fr["right"][0] - fr["left"][1]
    th = max(fr["bot"][1] - fr["bot"][0], fr["left"][1] - fr["left"][0]) + 1
    areas = ndimage.sum(m, lab, index=np.arange(1, n + 1))
    for i, s in enumerate(ndimage.find_objects(lab)):
        w = s[1].stop - s[1].start
        # long and thin: a letter is short, a word of joined letters is thick for its width
        keep[i + 1] = w > 0.06 * width and areas[i] / w < 2.5 * th
    m = keep[lab]
    out = []
    left_in, right_in = fr["left"][1] + 4, fr["right"][0] - 4
    for x in at:
        col = xa.to_pixel(x)
        c = min(max(col, left_in + 2), right_in - 2)
        runs = _col_runs(m, c)
        if not runs:
            out.append({"x": x, "y": None, "note": "black line not visible at this column (under the coloured lines)"})
            continue
        centre, ht, a, z = max(runs, key=lambda t: t[1])
        note = note0 + "; averaged model (black line)"
        if abs(c - col) > 1:
            note += f"; on the frame edge, read {abs(c - col):.0f} px inside it"
        half = ht / 2.0 + mis_y + 1.0
        y = ya.to_value(centre)
        v1, v2 = ya.to_value(centre - half), ya.to_value(centre + half)
        out.append({"x": x, "y": float(y), "lo": float(min(v1, v2)), "hi": float(max(v1, v2)),
                    "px": [float(col), float(centre)], "px_lo": float(centre + half), "px_hi": float(centre - half),
                    "note": note})
    return out


def _fill_ticks(mask, black, fr):
    """Black inward ticks are drawn over the curves: fill a tick's pixels in the colour mask where
    the colour is present on both sides of it."""
    m = mask.copy()
    th = max(fr["bot"][1] - fr["bot"][0], fr["left"][1] - fr["left"][0]) + 1
    limx = int(0.15 * (fr["bot"][0] - fr["top"][1])) + 2
    for p in _ticks(black, fr, "x"):
        c0, c1 = int(p) - th - 2, int(p) + th + 2
        for rows in (slice(fr["top"][1] + 1, fr["top"][1] + 1 + limx), slice(fr["bot"][0] - limx, fr["bot"][0])):
            both = mask[rows, c0] & mask[rows, c1]
            m[rows, c0:c1 + 1] |= both[:, None]
    limy = int(0.15 * (fr["right"][0] - fr["left"][1])) + 2
    for p in _ticks(black, fr, "y"):
        r0, r1 = int(p) - th - 2, int(p) + th + 2
        for cols in (slice(fr["left"][1] + 1, fr["left"][1] + 1 + limy), slice(fr["right"][0] - limy, fr["right"][0])):
            both = mask[r0, cols] & mask[r1, cols]
            m[r0:r1 + 1, cols] |= both[None, :]
    return m
