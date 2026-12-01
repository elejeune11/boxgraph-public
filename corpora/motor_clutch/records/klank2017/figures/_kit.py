"""Shared reading code for the Excel-style data figures of Klank et al. 2017 (Figs. 2B, 4B, 4C, 4E).

Each reading file (figures/<reading id>.py) holds a CONFIG dict and calls one reader below; it pins
this file's SHA-256, because the build caches a reading by the reading file's bytes.

Everything is found in the image. Typed in are only the printed tick labels, which side and
colour an axis is, and which hue a series is drawn in (from the figure's legend).

Axes. An axis line is the longest straight run of the axis colour (a y axis in a given band of
columns, the x axis in the lower part of the crop). Tick marks are short runs of the same colour
leaving the line outward; their centres are matched in order to the printed labels from the low
end. When one tick fewer than the labels is found and the lowest label sits at the corner, the x
axis line is that tick if it continues the spacing. A straight line is fitted; its largest misfit
in pixels widens every interval.

Markers. A coloured marker is a blob of its series' hue (lines of the same hue are removed by an
opening wider than a line). Its value is the middle of its bounding box. A blob shorter than the
series' usual marker is partly hidden under another marker: its centre is then anywhere that a
marker of full size covering the visible part could be, and the interval says so. A black marker
(Fig. 4B) is the widest disc in the black ink near the given x (the distance transform's maximum).

Error bars. The stem is the black ink in a narrow band at the marker's middle column, outward from
the marker's edge (past its black outline); its end is the cap (a horizontal stroke at least
2.5 stem widths wide). A stem that does not leave the marker is a bar hidden by the marker: its
end is at most the marker's edge. A stem that ends on another series' marker or crosses the x
axis is taken as the mirror of the other end, and the reading says so.
"""
from __future__ import annotations

import numpy as np
from scipy import ndimage


# ---------------------------------------------------------------- masks
def dark(img, thr=110):
    return img[:, :, :3].max(axis=2) < thr


def grey(img):
    a = img[:, :, :3].astype(int)
    return (a.max(axis=2) - a.min(axis=2) < 25) & (a.mean(axis=2) > 110) & (a.mean(axis=2) < 195)


def hue(img, name):
    r, g, b = (img[:, :, i].astype(int) for i in range(3))
    if name == "blue":
        return (b - np.maximum(r, g) > 60)
    if name == "red":
        return (r - np.maximum(g, b) > 90)
    if name == "green":
        return (g - np.maximum(r, b) > 60)
    if name == "magenta":
        return (r - g > 90) & (b - g > 60)
    raise ValueError(name)


def axis_mask(img, colour):
    return grey(img) if colour == "grey" else dark(img)


def coloured(img):
    a = img[:, :, :3].astype(int)
    return a.max(axis=2) - a.min(axis=2) > 60


def _runs(idx):
    out = []
    for i in idx:
        if out and i == out[-1][1] + 1:
            out[-1][1] = i
        else:
            out.append([i, i])
    return [tuple(r) for r in out]


def _longest(v, gap=2):
    best, cur, start, bs, be, g = 0, 0, None, 0, 0, 0
    for i, x in enumerate(v):
        if x:
            if start is None:
                start = i
            cur = i - start + 1
            g = 0
            if cur > best:
                best, bs, be = cur, start, i
        else:
            if start is not None:
                g += 1
                if g > gap:
                    start, g = None, 0
    return best, bs, be


# ---------------------------------------------------------------- axes
class Axis:
    def __init__(self, marks):
        p = np.array([m[0] for m in marks], float)
        v = np.array([m[1] for m in marks], float)
        self.b, self.a = np.polyfit(p, v, 1)
        self.misfit = float(np.max(np.abs(self.a + self.b * p - v)) / abs(self.b)) if len(p) > 2 else 0.0
        self.marks = marks

    def val(self, px):
        return float(self.a + self.b * px)

    def px(self, v):
        return float((v - self.a) / self.b)


def y_line(m, lo, hi, outer="left", gap=2):
    H, W = m.shape
    runs = {c: _longest(m[:, c], gap) for c in range(max(0, lo), min(W, hi))}
    best = max(r[0] for r in runs.values())
    cols = sorted(c for c, r in runs.items() if r[0] >= 0.9 * best)
    groups = _runs(cols)
    g = groups[0] if outer == "left" else groups[-1]
    tops = [runs[c][1] for c in range(g[0], g[1] + 1)]
    bots = [runs[c][2] for c in range(g[0], g[1] + 1)]
    return g[0], g[1], int(np.median(tops)), int(np.median(bots))


def x_line(m, lo_frac=0.4):
    H, W = m.shape
    runs = {r: _longest(m[r, :]) for r in range(int(H * lo_frac), H)}
    best = max(v[0] for v in runs.values())
    rows = sorted(r for r, v in runs.items() if v[0] >= 0.9 * best)
    rb = max(runs, key=lambda r: runs[r][0])
    g = [g for g in _runs(rows) if g[0] <= rb <= g[1]][0]
    return g[0], g[1], int(np.median([runs[r][1] for r in range(g[0], g[1] + 1)])), \
        int(np.median([runs[r][2] for r in range(g[0], g[1] + 1)]))


def _tick_runs(m, start, step, along, horiz, tmin, tmax):
    lens = []
    for t in along:
        n, p = 0, start
        lim = m.shape[1] if horiz else m.shape[0]
        while 0 <= p < lim and (m[t, p] if horiz else m[p, t]):
            n += 1
            p += step
        lens.append(n)
    ok = [i for i, n in enumerate(lens) if tmin <= n <= tmax]
    out = []
    for s, e in _runs(ok):
        if e - s + 1 > 40:
            continue
        out.append((along[0] + (s + e) / 2.0 + 0.5, float(max(lens[s:e + 1]))))
    if out:
        Ls = [L for _, L in out]
        best = max(Ls, key=lambda L0: sum(1 for L1 in Ls if abs(L1 - L0) <= max(5, 0.2 * L0)))
        out = [(p, L) for p, L in out if abs(L - best) <= max(5, 0.2 * best)]
    return [p for p, _ in out]


def _match(pos, labels, corner=None):
    pos = sorted(pos)
    # a mark at either end off the regular spacing is not a tick (a marker's outline at the corner)
    while len(pos) >= 4:
        sp = float(np.median(np.diff(pos)))
        if abs(pos[1] - pos[0] - sp) > 0.03 * sp:
            pos = pos[1:]
        elif abs(pos[-1] - pos[-2] - sp) > 0.03 * sp:
            pos = pos[:-1]
        else:
            break
    if len(pos) == len(labels) - 1 and corner is not None:
        sp = np.median(np.diff(pos)) if len(pos) > 1 else None
        if sp and abs((pos[0] - corner) - sp) < 0.05 * sp:
            pos = [corner] + pos
    if len(pos) == len(labels):
        return pos, labels
    if 2 <= len(pos) < len(labels) and corner is not None and pos[0] - corner > 4:
        # the lowest label sits at the corner (the other axis line); a hidden tick leaves a gap
        sp = float(min(np.diff(pos)))
        k0 = (pos[0] - corner) / sp
        if abs(k0 - round(k0)) < 0.03 * max(1, round(k0)):
            pos = [corner] + pos
    if 2 <= len(pos) < len(labels):
        # some ticks hidden (under a marker): the ticks found, on the evenly spaced label grid
        # from the low end (the lowest label's tick is found at the corner)
        sp = float(min(np.diff(pos)))
        k = [int(round((p - pos[0]) / sp)) for p in pos]
        if len(set(k)) == len(k) and k[-1] <= len(labels) - 1:
            b, a = np.polyfit(k, pos, 1)
            if max(abs(a + b * j - p) for p, j in zip(pos, k)) < 0.02 * b:
                return pos, [labels[j] for j in k]
    raise RuntimeError(f"{len(pos)} ticks for {len(labels)} labels: {[round(p, 1) for p in pos]}")


def calibrate(img, cfg):
    """cfg: ylabels (low to high), yside, ycolour ('black'|'grey'), yband (fractions of the width
    where the y axis line lies), xlabels (optional), tick (min, max px)."""
    H, W = img.shape[:2]
    my = axis_mask(img, cfg.get("ycolour", "black"))
    mx = dark(img)
    lo, hi = cfg.get("yband", (0.0, 0.6))
    side = cfg.get("yside", "left")
    # an axis line may pass under a marker sitting on it: gaps up to axis_gap px are bridged
    c0, c1, top, bot = y_line(my, int(lo * W), int(hi * W), outer=side, gap=cfg.get("axis_gap", 2))
    r0, r1, xl, xr = x_line(mx)
    tmin, tmax = cfg.get("tick", (12, 80))
    along = list(range(max(0, top - 6), min(H, r1 + 6)))
    if side == "left":
        yt = _tick_runs(my, c0 - 1, -1, along, True, tmin, tmax)
    else:
        yt = _tick_runs(my, c1 + 1, +1, along, True, tmin, tmax)
    corner = (r0 + r1) / 2 + 0.5
    yt = [p for p in yt if abs(p - corner) > 4] if cfg.get("drop_corner_tick") else yt
    ypos, ylab = _match([-p for p in yt], cfg["ylabels"], corner=-corner)
    ya = Axis([(-p, v) for p, v in zip(ypos, ylab)])
    xa = None
    if cfg.get("xlabels"):
        along = list(range(max(0, min(xl, c0) - 4), min(W, xr + 6)))
        xt = _tick_runs(mx, r1 + 1, +1, along, False, tmin, tmax)
        xpos, xlab = _match(xt, cfg["xlabels"], corner=(c0 + c1) / 2 + 0.5 if side == "left" else None)
        xa = Axis(list(zip(xpos, xlab)))
    info = {"ycol": (c0, c1), "ytop": top, "xrow": (r0, r1), "xleft": xl, "xright": xr}
    return xa, ya, info


def _note(xa, ya):
    s = f"y axis: {len(ya.marks)} ticks matched to labels, misfit {ya.misfit:.2f} px"
    if xa is not None:
        s += f"; x axis: {len(xa.marks)} ticks, misfit {xa.misfit:.2f} px"
    return s


def _yint(ya, ra, rb):
    a, b = ya.val(ra), ya.val(rb)
    return min(a, b), max(a, b)


# ---------------------------------------------------------------- error bars
def _width(bk, r, c, band=3):
    H, W = bk.shape
    if not (0 <= r < H):
        return 0
    seg = bk[r, max(0, c - band):c + band + 1]
    if not seg.any():
        return 0
    a = b = max(0, c - band) + int(np.argmax(seg))
    while a > 0 and bk[r, a - 1]:
        a -= 1
    while b < W - 1 and bk[r, b + 1]:
        b += 1
    return b - a + 1


def bar_end(bk, other, c, edge, step, xrow, out_rows=0, stem_min=4, cap_min=30, on_line=0, same=None):
    """Walk from a marker's edge row outward (step -1 up, +1 down) along column c; out_rows is the
    thickness of the marker's black outline. Returns (kind, row, half): kind 'cap', 'stem',
    'inside', 'other' or 'axis'."""
    H = bk.shape[0]
    if xrow is not None and step > 0 and edge >= xrow[0] - 2:
        return ("axis", None, 0)  # the marker sits on the x axis: below it are the axis and its tick
    r = edge
    last, gap, ws = None, 0, []
    if on_line:
        # the stem runs along an axis line: the cap is the first stroke that reaches out on both
        # sides of the line (a tick mark reaches out on one side only)
        def both(rr):
            # black (or a dot of the series drawn over the cap) reaching out on both sides, ending in black
            row = bk[rr] | (same[rr] if same is not None else False)
            if not row[c]:
                return False
            a = b = c
            while a > 0 and row[a - 1]:
                a -= 1
            while b < len(row) - 1 and row[b + 1]:
                b += 1
            return (bk[rr, a] and bk[rr, b] and (c - a) >= cap_min / 2 + on_line
                    and (b - c) >= cap_min / 2 + on_line)
        n = 0
        r = edge + step * (out_rows + 3)  # past the marker's own outline
        while 0 <= r < H and n < 2000:
            if xrow is not None and xrow[0] - 2 <= r <= xrow[1] + 2:
                return ("axis", None, 0)
            if both(r):
                rows = [r]
                while both(r + step) and len(rows) < 40:
                    r += step
                    rows.append(r)
                return ("cap", (min(rows) + max(rows)) / 2 + 0.5, len(rows) / 2)
            if not bk[r, c] and not (same is not None and same[r, c]):
                break
            r += step
            n += 1
        return ("inside", edge + step * out_rows, 0)
    while 0 <= r < H and gap <= 2:
        if xrow is not None and xrow[0] - 2 <= r <= xrow[1] + 2:
            return ("axis", None, 0)
        w = _width(bk, r, c)
        if not w and same is not None and same[r, c]:
            # a dot of the same series drawn over the stem: bridged
            r += step
            continue
        if w:
            gap = 0
            last = r
            ws.append(w)
        else:
            gap += 1
            if other is not None and other[r, max(0, c - 3):c + 4].any():
                return ("other", last, 0)
        r += step
    if last is None or abs(last - edge) <= out_rows + stem_min:
        return ("inside", edge + step * out_rows, 0)
    # the cap: the block of wide rows (at least cap_min px, about as wide as the outermost row)
    # at the stem's end
    rows = []
    rr = last
    w_end = _width(bk, last, c)
    if w_end >= cap_min:
        while abs(rr - edge) > out_rows and _width(bk, rr, c) >= 0.8 * w_end and len(rows) < 40:
            rows.append(rr)
            rr -= step
    if rows:
        return ("cap", (min(rows) + max(rows)) / 2 + 0.5, (len(rows)) / 2)
    return ("stem", last + 0.5, 0)


def outline(bk, row, c_left, c_right):
    """Thickness of a marker's black outline: the black run sideways from its fill edge."""
    th = []
    for c, step in ((c_left, -1), (c_right, +1)):
        n = 0
        while 0 <= c < bk.shape[1] and bk[row, c] and n < 30:
            n += 1
            c += step
        th.append(n)
    return int(min(th))


def attach_bars(rd, bk, other, c, top_edge, bot_edge, rc, ya, xrow, notes, h0, out_rows=0, on_line=0, same=None,
                cap_min=30):
    """on_line: the half-width in px of an axis line the stem runs along (0: none); same: the
    series' own hue, whose dots drawn over a stem are bridged; cap_min: narrowest cap in px."""
    res = {"hi": bar_end(bk, other, c, top_edge, -1, xrow, out_rows, on_line=on_line, same=same, cap_min=cap_min),
           "lo": bar_end(bk, other, c, bot_edge, +1, xrow, out_rows, on_line=on_line, same=same, cap_min=cap_min)}
    if on_line:
        notes.append("the bar runs along the y axis line: its ends are the first strokes reaching out on both sides of the line")
    rows = {}
    for name, step in (("hi", -1), ("lo", +1)):
        kind, row, half = res[name]
        word = "upper" if step < 0 else "lower"
        if kind == "cap":
            rows[name] = (row, half + h0)
        elif kind == "stem":
            rows[name] = (row, h0 + 6)
            notes.append(f"{word} bar: no cap found, the stem's visible end (widened by 6 px)")
        elif kind == "inside":
            rows[name] = (row, h0)
            notes.append(f"{word} bar end inside the marker: at most the marker's edge")
    for name, step in (("hi", -1), ("lo", +1)):
        if name in rows:
            continue
        oth = "lo" if name == "hi" else "hi"
        word = "upper" if step < 0 else "lower"
        why = "the x axis" if res[name][0] == "axis" else "another marker"
        if oth in rows:
            orow, oh = rows[oth]
            rows[name] = (2 * rc - orow, oh)
            notes.append(f"{word} bar end hidden by {why}: taken as the mirror of the other end")
    if "hi" not in rows or "lo" not in rows:
        notes.append("error bar not read: both ends hidden")
        return
    for name, step in (("hi", -1), ("lo", +1)):
        row, wid = rows[name]
        rd[f"bar_{name}"] = ya.val(row)
        rd[f"bar_{name}_outer"] = ya.val(row + step * wid)
    rd["px_lo"] = rows["hi"][0]
    rd["px_hi"] = rows["lo"][0]


# ---------------------------------------------------------------- black disc markers (Fig. 4B)
def read_black_markers(img, at, cfg):
    xa, ya, info = calibrate(img, cfg)
    bk = dark(img)
    H, W = bk.shape
    c0, c1 = info["ycol"]
    r0, r1 = info["xrow"]
    edt = ndimage.distance_transform_edt(bk)
    h0 = 1.0 + max(ya.misfit, 0.0)
    out = []
    for x in at:
        c = xa.px(float(x))
        win = cfg.get("win", 40)
        sl = edt[:, max(c1 + 3, int(c - win)):int(c + win) + 1].copy()
        sl[r1 + 1:, :] = 0  # below the x axis: labels
        R = float(sl.max())
        rr, cc = np.nonzero(sl >= R - 1.0)
        cc = cc + max(c1 + 3, int(c - win))
        rc = (rr.min() + rr.max()) / 2 + 0.5
        ccen = (cc.min() + cc.max()) / 2 + 0.5
        lo, hi = _yint(ya, rr.min() + 0.5 - h0, rr.max() + 0.5 + h0)
        rd = {"x": float(x), "y": ya.val(rc), "lo": lo, "hi": hi, "px": [ccen, rc]}
        notes = [f"x as given (column {c:.0f}); widest black disc, radius {R:.1f} px, centre column {ccen:.0f} (x read back {xa.val(ccen):.4g})"]
        ci = int(round(ccen))
        # the disc's edge along its middle column: where the black run through the centre ends
        top = int(rc)
        while top > 0 and edt[top, ci] > 0.5 * R:
            top -= 1
        bot = int(rc)
        while bot < H - 1 and edt[bot, ci] > 0.5 * R:
            bot += 1
        # the edge of the disc (radius R from the centre) rather than of the line through it
        top_e, bot_e = int(rc - R), int(rc + R)
        attach_bars(rd, bk, None, ci, top_e, bot_e, rc, ya, (r0, r1), notes, h0)
        rd["note"] = "; ".join(notes) + "; " + _note(xa, ya)
        out.append(rd)
    return out


# ---------------------------------------------------------------- coloured markers
def _blobs(mask, open_r):
    if open_r:
        y, x = np.ogrid[-open_r:open_r + 1, -open_r:open_r + 1]
        mask = ndimage.binary_opening(mask, structure=(x * x + y * y <= open_r * open_r))
    lab, n = ndimage.label(mask)
    out = []
    for j, sl in enumerate(ndimage.find_objects(lab), start=1):
        if sl is None:
            continue
        sub = lab[sl] == j
        filled = ndimage.binary_fill_holes(sub)
        out.append({"r0": sl[0].start, "r1": sl[0].stop - 1, "c0": sl[1].start, "c1": sl[1].stop - 1,
                    "area": int(sub.sum()), "filled": int(filled.sum()),
                    "cr": float(np.nonzero(filled)[0].mean() + sl[0].start),
                    "cc": float(np.nonzero(filled)[1].mean() + sl[1].start)})
    return out


def _pick_marker(blobs, kind, min_area):
    ok = [b for b in blobs if b["filled"] >= min_area]
    if kind == "ring":
        ok = [b for b in ok if b["filled"] > 1.1 * b["area"]]
    elif kind == "solid":
        ok = [b for b in ok if b["filled"] <= 1.05 * b["area"]]
    return ok


def _centre(b, Hm, Wm):
    """The centre of a marker from its visible bounding box; a box shorter (narrower) than the
    usual marker is a partly hidden marker: its centre may lie anywhere a full marker covers it."""
    h, w = b["r1"] - b["r0"] + 1, b["c1"] - b["c0"] + 1
    if h >= 0.9 * Hm:
        rlo = rhi = (b["r0"] + b["r1"] + 1) / 2
    else:
        rlo, rhi = b["r1"] + 1 - Hm / 2, b["r0"] + Hm / 2
        rlo, rhi = min(rlo, rhi), max(rlo, rhi)
    if w >= 0.9 * Wm:
        clo = chi = (b["c0"] + b["c1"] + 1) / 2
    else:
        clo, chi = b["c1"] + 1 - Wm / 2, b["c0"] + Wm / 2
    return rlo, rhi, (clo + chi) / 2, h < 0.9 * Hm


def read_column_markers(img, at, cfg):
    """Markers of one hue at given x (Fig. 4C, where lines of the same hue run into the markers and
    markers overlap). In a band of columns narrower than a marker, centred on x, a marker is a run
    of rows where the hue fills most of the band (a line crossing the band fills it for a few rows
    only). The longest such run is the marker's visible part; one shorter than the series' usual
    marker (the longest run among all x) is partly hidden, and its centre may lie anywhere a full
    marker covers it."""
    xa, ya, info = calibrate(img, cfg)
    H, W = img.shape[:2]
    m = hue(img, cfg["hue"])
    half = cfg.get("half", 12)
    bk = dark(img)
    other = coloured(img) & ~m
    h0 = 1.0 + max(ya.misfit, 0.0)
    runs = {}
    for x in at:
        c = int(round(xa.px(float(x))))
        frac = m[:info["xrow"][0], c - half:c + half + 1].mean(axis=1)
        rows = [r for r in range(len(frac)) if frac[r] >= cfg.get("fill", 0.7)]
        rr = [g for g in _runs(rows) if g[1] - g[0] + 1 >= cfg.get("min_rows", 10)]
        g = max(rr, key=lambda g: g[1] - g[0]) if rr else None
        if g is not None:
            # the marker's extent along its middle column: the band's run grown through the hue
            # (a diamond's or a triangle's tip is narrower than the band)
            t0, t1 = g
            while t0 > 0 and m[t0 - 1, c - 1:c + 2].any():
                t0 -= 1
            while t1 < H - 1 and m[t1 + 1, c - 1:c + 2].any():
                t1 += 1
            g = (t0, t1)
        runs[x] = (c, g)
    Hm = float(max(g[1] - g[0] + 1 for _, g in runs.values() if g is not None))
    hm_from = "the longest run among the x read"
    if cfg.get("legend"):
        # the series' marker in the legend is drawn whole: its height is the usual height
        fx0, fy0, fx1, fy1 = cfg["legend"]
        sub = m[int(fy0 * H):int(fy1 * H), int(fx0 * W):int(fx1 * W)]
        if sub.any():
            cs = sub.sum(axis=0)
            top_cols = np.nonzero(cs >= 0.9 * cs.max())[0]
            cl = int(round((top_cols.min() + top_cols.max()) / 2))
            frac = sub[:, max(0, cl - half):cl + half + 1].mean(axis=1)
            rr = _runs([r for r in range(len(frac)) if frac[r] >= cfg.get("fill", 0.7)])
            if rr:
                Hm = float(max(g[1] - g[0] + 1 for g in rr))
                hm_from = "the series' marker in the legend"
    out = []
    for x in at:
        c, g = runs[x]
        if g is None:
            out.append({"x": float(x), "y": None, "note": "no marker of this hue visible at this x (hidden under others)"})
            continue
        Hx, how = Hm, hm_from
        if cfg.get("size_from") == "width":
            # a square marker: its height is its width, which shows whole in its visible rows
            wid = []
            for r in range(g[0], g[1] + 1):
                a = b2 = c
                while a > 0 and m[r, a - 1]:
                    a -= 1
                while b2 < W - 1 and m[r, b2 + 1]:
                    b2 += 1
                wid.append(b2 - a + 1)
            Hx, how = float(np.median(wid)), "the marker's own width (a square)"
        b = {"r0": g[0], "r1": g[1], "c0": c - half, "c1": c + half}
        rlo, rhi, _, partial = _centre(b, Hx, 2 * half + 1)
        side = ""
        if partial:
            # which side is hidden: other colour just beyond that edge (past the black outline)
            def beyond(r, step):
                n = 0
                while 0 <= r < H and n < 25:
                    if other[r, c - half:c + half + 1].any():
                        return True
                    r += step
                    n += 1
                return False
            up, down = beyond(g[0] - 1, -1), beyond(g[1] + 1, +1)
            if down and not up:
                rlo = rhi = g[0] + Hx / 2
                side = "; its top edge is visible, its lower part hidden: centre half a marker below the top"
            elif up and not down:
                rlo = rhi = g[1] + 1 - Hx / 2
                side = "; its bottom edge is visible, its upper part hidden: centre half a marker above the bottom"
        rc = (rlo + rhi) / 2
        lo, hi = _yint(ya, rlo - h0, rhi + h0)
        rd = {"x": float(x), "y": ya.val(rc), "lo": lo, "hi": hi, "px": [c + 0.5, rc]}
        notes = [f"x as given (column {c}); marker rows {g[0]}-{g[1]} (full height {Hx:.0f} px, from {how})"]
        if partial:
            notes.append("partly hidden under another marker" + (side or ": centre anywhere a full marker covers the visible part"))
        if cfg.get("error_bars", True):
            r_mid = int((g[0] + g[1]) / 2)
            a = b2 = c
            while a > 0 and m[r_mid, a - 1]:
                a -= 1
            while b2 < W - 1 and m[r_mid, b2 + 1]:
                b2 += 1
            th = outline(bk, r_mid, a - 1, b2 + 1)
            attach_bars(rd, bk, other, c, g[0] - 1, g[1] + 1, rc, ya, info["xrow"], notes, h0, th)
        rd["note"] = "; ".join(notes) + "; " + _note(xa, ya)
        out.append(rd)
    return out


def read_conditions(img, at, cfg):
    """One marker per condition, each condition its own hue (cfg['series']: [[index, hue], ...]);
    x is the condition's index, read at the indices in `at`."""
    out = []
    for x in at:
        hues = [h for i, h in cfg["series"] if float(i) == float(x)]
        if not hues:
            out.append({"x": float(x), "y": None, "note": "no series has this index"})
            continue
        r = read_colour_markers(img, [], dict(cfg, hue=hues[0], index=float(x)))[0]
        r["note"] = f"series {hues[0]}: " + r.get("note", "")
        out.append(r)
    return out


def read_colour_markers(img, at, cfg):
    """Markers of one hue. With `at` empty: every marker of the series, x from the image, unless
    cfg['index'] gives the series a fixed x (a condition number): then that x. With `at`: the
    marker nearest each x column."""
    xa, ya, info = calibrate(img, cfg)
    H, W = img.shape[:2]
    m = hue(img, cfg["hue"])
    for fx0, fy0, fx1, fy1 in cfg.get("exclude", []):
        m[int(fy0 * H):int(fy1 * H), int(fx0 * W):int(fx1 * W)] = False
    blobs = _pick_marker(_blobs(m, cfg.get("open", 0)), cfg.get("kind", "any"), cfg.get("min_area", 400))
    if not blobs:
        return [{"x": float(cfg.get("index", 0)), "y": None, "note": "no marker of this hue found"}]
    full = [b for b in blobs if b["filled"] >= 0.8 * max(bb["filled"] for bb in blobs)]
    Hm = float(np.median([b["r1"] - b["r0"] + 1 for b in full]))
    Wm = float(np.median([b["c1"] - b["c0"] + 1 for b in full]))
    bk = dark(img)
    other = coloured(img) & ~hue(img, cfg["hue"])
    h0 = 1.0 + max(ya.misfit, 0.0)
    out = []
    if "index" in cfg:
        chosen = [(float(cfg["index"]), max(blobs, key=lambda b: b["filled"]))]
    elif at:
        chosen = []
        for x in at:
            c = xa.px(float(x))
            near = [b for b in blobs if abs((b["c0"] + b["c1"]) / 2 - c) <= cfg.get("win", 0.6) * Wm]
            chosen.append((float(x), max(near, key=lambda b: b["filled"]) if near else None))
    else:
        chosen = [(None, b) for b in sorted(full, key=lambda b: b["c0"])]
    for x, b in chosen:
        if b is None:
            out.append({"x": x, "y": None, "note": "no marker of this hue near this x"})
            continue
        rlo, rhi, cc, partial = _centre(b, Hm, Wm)
        if x is None:
            x = xa.val(cc)
        rc = (rlo + rhi) / 2
        lo, hi = _yint(ya, rlo - h0, rhi + h0)
        rd = {"x": float(x), "y": ya.val(rc), "lo": lo, "hi": hi, "px": [cc, rc]}
        notes = [f"marker box rows {b['r0']}-{b['r1']}, columns {b['c0']}-{b['c1']} (usual size {Hm:.0f} x {Wm:.0f} px)"]
        if partial:
            notes.append("partly hidden under another marker: centre anywhere a full marker covers the visible part")
        if abs(b["cr"] - (b["r0"] + b["r1"] + 1) / 2) > 2 and not partial:
            # a triangle: its area centroid and its box middle differ; both are in the interval
            lo2, hi2 = _yint(ya, min(rc, b["cr"]) - h0, max(rc, b["cr"]) + h0)
            rd["lo"], rd["hi"] = lo2, hi2
            notes.append("box middle and area centroid differ (a triangle): the interval spans both")
        if cfg.get("error_bars", True):
            ci = int(round(cc))
            mid = int(round((b["r0"] + b["r1"]) / 2))
            row = np.nonzero(m[mid, b["c0"]:b["c1"] + 1])[0]
            th = outline(bk, mid, b["c0"] + int(row.min()) - 1, b["c0"] + int(row.max()) + 1) if len(row) else 0
            on_line = 0
            # the marker sits on a y axis line (a long vertical black line): the stem is the line
            line_cols = [cc for cc in range(ci - 12, ci + 13)
                         if 0 <= cc < W and _longest(bk[:, cc], 200)[0] >= 0.5 * H]
            if line_cols:
                yc0, yc1 = min(line_cols), max(line_cols)
                ci = int(round((yc0 + yc1) / 2))
                on_line = int((yc1 - yc0 + 1) / 2) + 1
            attach_bars(rd, bk, other, ci, b["r0"] - 1, b["r1"] + 1, rc, ya, info["xrow"], notes, h0, th, on_line,
                        same=ndimage.binary_dilation(hue(img, cfg["hue"]), iterations=3), cap_min=cfg.get("cap_min", 30))
        rd["note"] = "; ".join(notes) + "; " + _note(xa, ya)
        out.append(rd)
    return out
