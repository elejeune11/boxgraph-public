"""Fig. 6 (p. 14): the circles (experimental estimates of g_Na of axon 17) of the twelve records A
(top) to L (bottom), each on its own zero line and on the scale bracket of its group.

Everything is found in the crop; the only numbers typed in are the printed labels (0 ... 11 msec,
the brackets 10.0, 1.0 and 0.1 m.mho/cm2) and the limits named below.

Time. The lowest long horizontal line is the time bar; its twelve upward marks are matched to the
printed 0 ... 11 msec. The figure has no ordinate line. The circles stand in twelve columns (one
per sampling time, a circle per record), and every column leans the same way: lower records
stand further right. The lean (columns per row) is fitted to all columns of circles at once
(`lean`) and time is read along it: t = time bar at (column - lean x (row - row of the bar)).
The time vertically above the bar is given in each note. (Vertically, the steep rise of records
A to D starts left of the mark 0, that is before the step.)

Circles. Between the two ends of the time bar and above it, a circle is found by the paper it
encloses: an enclosed region whose height and width are within `LOW` ... `HIGH` of the median of
the round ones, nearly equal, and mostly filled. Its centre is the centroid of that region (a
speck of ink inside filled in). A region smaller than the median (a thick ring, a line through
the circle) gets a wider interval. Left out: the band of the time axis where the letters A to L
are printed (`LETTERS`, msec on the bar: the loop of B is of circle size; no circle stands there).

Records. The circles are grouped into columns along the lean (gaps wider than `GAP` px). In a
column of twelve the records are A to L from the top (the curves do not cross). In a column with
fewer, a circle goes to the record whose circle in the nearest full column is nearest in row, if
that is less than half as far as the second nearest; otherwise it is returned without a value.

Zero lines. Each record has its depolarization printed at the left, on the level of its zero
line. The labels are the twelve blocks of ink in the strip left of the time bar. The zero line
of a record is the thin level line nearest its label (within `NEAR` px) in the columns up to
`ZONE` msec, with the circles erased; it is then followed to the right for as long as it stays a
separate line with the record's curve above it (within `ABOVE` px): in A to H the curve comes
down onto the line and the single line that goes on is not used; in I to L the zero line runs
the whole width. Beyond what was followed the line is continued with the tilt (`tilt`, rows per
column) of the zero lines that run the whole width; half the spread of their tilts times the
distance goes into the interval.

Scales. Right of the end of the time bar stand three brackets (tall vertical strokes with two
arms), labelled 10.0, 1.0 and 0.1 from the top, and three long level strokes that close off
three groups of records: a record takes the bracket that stands in its group (A to H: 10.0;
I, J: 1.0; K, L: 0.1). A bracket's length is taken between the centres of its arms; half an
arm's thickness over that length is the relative uncertainty of the scale.

Interval (95%): `HOLE_PX` for the centre (+ half of what a small hole lacks) + `ZERO_PX` for the
zero line + tilt spread x distance beyond the followed line, in rows; and the scale's relative
uncertainty times the value.
"""
import importlib.util
import os

import numpy as np
from scipy import ndimage as ndi

_d = os.path.dirname(os.path.abspath(__file__))


def _load(name):
    s = importlib.util.spec_from_file_location(name, os.path.join(_d, name + ".py"))
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


H = _load("_hh")
D = H.D

RECORDS = "ABCDEFGHIJKL"
XL = list(range(0, 12))
BRACKETS = [10.0, 1.0, 0.1]   # the printed labels of the three brackets, from the top
LETTERS = (10.2, 10.8)        # msec on the bar: the letters A to L
ZONE = 2.6                    # msec: up to here the zero line of every record stands apart from its curve
NEAR = 30                     # px: a zero line lies this near the centre of its label
ABOVE = 200                   # px: the record's curve stands at most this far above its zero line
GAP = 25                      # px: columns of circles are further apart than this along the lean
LOW, HIGH = 0.68, 1.25
HOLE_PX = 3.0
ZERO_PX = 2.0
THIN = (6, 26)                # rows: the thickness of a drawn line


def _runs(v):
    d = np.flatnonzero(np.diff(np.concatenate(([0], v.astype(np.int8), [0]))))
    return [(int(a), int(b) - 1) for a, b in zip(d[0::2], d[1::2])]


def _time_axis(g):
    ink = g["ink"]
    Hh, W = ink.shape
    rl = np.array([D._longest_run(ink[r])[0] for r in range(Hh)])
    r0, r1 = H._bands(rl >= 0.5 * W)[-1]
    g["xband"] = (r0, r1)
    g["bar_row"] = (r0 + r1) / 2 + 0.5
    # the bar is not quite level: its extent is taken over a band of rows around it
    cols = max(_runs(ink[r0 - 15:r1 + 16].any(axis=0)), key=lambda ab: ab[1] - ab[0])
    g["bar"] = cols
    above = {c: H._run_from(ink[:r0, c][::-1]) for c in range(cols[0], cols[1] + 1)}
    xc = H._groups(sorted(c for c, n in above.items() if 25 <= n <= 400), 40)
    xt = H._subset(xc, XL)
    g["x"] = D.Axis("linear", list(zip(xt, XL)))
    g["xmis"] = max(g["x"].residual_px, 0.5)


def _labels(g):
    """Centre rows of the twelve depolarizations printed left of the records."""
    ink = g["ink"]
    b0 = g["bar"][0]
    strip = ink[:g["xband"][0] - 160, b0 - 260:b0 - 70].any(axis=1)
    strip = ndi.binary_closing(np.concatenate((np.zeros(20, bool), strip, np.zeros(20, bool))), np.ones(25, bool))[20:-20]
    bands = [(a, b) for a, b in H._bands(strip) if b - a + 1 >= 40]
    if len(bands) != 12:
        raise ValueError(f"expected twelve labels left of the records, found {bands}")
    g["labels"] = [(a + b) / 2 + 0.5 for a, b in bands]


def _circles(g):
    ink = g["ink"]
    b0, b1 = g["bar"]
    m = ink.copy()
    m[g["xband"][0] - 160:, :] = False
    m[:, :b0 - 60] = False
    m[:, b1 + 20:] = False
    filled = ndi.binary_fill_holes(m)
    hl, _ = ndi.label(~m & filled)
    hs = []
    for j, sl in enumerate(ndi.find_objects(hl), start=1):
        hc = hl[sl] == j
        h, w = hc.shape
        if not (12 <= h <= 60 and 12 <= w <= 60):
            continue
        hc = ndi.binary_fill_holes(hc)
        a, c = np.nonzero(hc)
        hs.append(dict(h=h, w=w, area=int(hc.sum()), sl=sl, row=float(a.mean() + sl[0].start + 0.5),
                       col=float(c.mean() + sl[1].start + 0.5)))
    rough = [q for q in hs if 20 <= q["h"] <= 50 and abs(q["h"] - q["w"]) <= 6 and q["area"] >= 0.68 * q["h"] * q["w"]]
    if len(rough) < 40:
        raise ValueError(f"only {len(rough)} round holes")
    size = g["hole_size"] = float(np.median([(q["h"] + q["w"]) / 2 for q in rough]))
    out = []
    holes = np.zeros_like(m)
    for q in hs:
        if not (LOW * size <= q["h"] <= HIGH * size and LOW * size <= q["w"] <= HIGH * size
                and abs(q["h"] - q["w"]) <= 10 and q["area"] >= 0.6 * q["h"] * q["w"]):
            continue
        t = g["x"].to_value(q["col"])
        if LETTERS[0] < t < LETTERS[1]:
            continue
        q["lack"] = max(0.0, size - min(q["h"], q["w"])) / 2
        out.append(q)
        holes[q["sl"]] |= True
    g["circles"] = out
    # the ink without the circles: for the zero lines
    ring = ndi.distance_transform_edt(~holes) <= 0.8 * size
    line = m.copy()
    line[ring] = False
    g["line"] = line


def _columns(g, s):
    cs = g["circles"]
    u = np.array([q["col"] - s * (q["row"] - g["bar_row"]) for q in cs])
    order = np.argsort(u)
    groups, cur = [], [int(order[0])]
    for i in order[1:]:
        if u[i] - u[cur[-1]] > GAP:
            groups.append(cur)
            cur = []
        cur.append(int(i))
    groups.append(cur)
    return u, groups


def _lean(g):
    """The common lean of the columns of circles (columns per row), by least squares."""
    best = None
    for s in np.arange(-0.03, 0.0301, 0.0005):
        u, groups = _columns(g, s)
        ss = sum(float(((u[gr] - u[gr].mean()) ** 2).sum()) for gr in groups)
        if best is None or ss < best[0]:
            best = (ss, s, groups)
    _, s0, groups = best
    cs = g["circles"]
    # col = a_j + s row, one a_j per column of circles
    rows = np.array([q["row"] for q in cs])
    cols = np.array([q["col"] for q in cs])
    num = den = 0.0
    for gr in groups:
        r, c = rows[gr], cols[gr]
        num += float(((r - r.mean()) * (c - c.mean())).sum())
        den += float(((r - r.mean()) ** 2).sum())
    s = num / den
    res = np.concatenate([(cols[gr] - cols[gr].mean()) - s * (rows[gr] - rows[gr].mean()) for gr in groups])
    g["lean"] = s
    g["lean_rms"] = float(np.sqrt(np.mean(res ** 2)))
    g["lean_se"] = float(np.sqrt(np.sum(res ** 2) / max(1, len(res) - len(groups) - 1) / den))
    _, g["columns"] = _columns(g, s)


def _assign(g):
    cs = g["circles"]
    for q in cs:
        q["rec"], q["sure"] = None, False
    full = []
    for gr in g["columns"]:
        if len(gr) == 12:
            for k, i in enumerate(sorted(gr, key=lambda i: cs[i]["row"])):
                cs[i]["rec"], cs[i]["sure"] = RECORDS[k], True
            full.append(gr)
    if not full:
        raise ValueError("no column of twelve circles")
    for gr in g["columns"]:
        if len(gr) == 12:
            continue
        c = np.mean([cs[i]["col"] for i in gr])
        ref = min(full, key=lambda f: abs(np.mean([cs[i]["col"] for i in f]) - c))
        ref = sorted(ref, key=lambda i: cs[i]["row"])
        for i in gr:
            d = np.array([abs(cs[j]["row"] - cs[i]["row"]) for j in ref])
            o = np.argsort(d)
            cs[i]["rec"] = RECORDS[int(o[0])]
            cs[i]["sure"] = bool(d[o[0]] < 0.5 * d[o[1]])
            cs[i]["why"] = "in a column of %d circles; nearest rows of the nearest full column %.0f and %.0f px away" % (
                len(gr), d[o[0]], d[o[1]])


def _zero_lines(g):
    line = g["line"]
    b0, b1 = g["bar"]
    zone_end = int(g["x"].to_pixel(ZONE))
    zeros = []
    for k, lab in enumerate(g["labels"]):
        pts = {}
        for c in range(b0 - 60, zone_end + 1):
            best = None
            for a, b in _runs(line[:, c]):
                ctr = (a + b) / 2 + 0.5
                if THIN[0] <= b - a + 1 <= THIN[1] and abs(ctr - lab) <= NEAR and (best is None or abs(ctr - lab) < abs(best - lab)):
                    best = ctr
            if best is not None:
                pts[c] = best
        if len(pts) < 150:
            raise ValueError(f"record {RECORDS[k]}: no zero line near its label (row {lab:.0f}): {len(pts)} columns")
        med = float(np.median(list(pts.values())))
        pts = {c: r for c, r in pts.items() if abs(r - med) <= 8}
        # to the right: the same line, while the record's curve stands apart above it
        last = [pts[c] for c in sorted(pts)[-60:]]
        for c in range(zone_end + 1, b1 + 1):
            ref = float(np.median(last[-60:]))
            rr = _runs(line[:, c])
            for i, (a, b) in enumerate(rr):
                ctr = (a + b) / 2 + 0.5
                if THIN[0] <= b - a + 1 <= THIN[1] and abs(ctr - ref) <= 6:
                    if i > 0 and a - rr[i - 1][1] <= ABOVE:
                        pts[c] = ctr
                        last.append(ctr)
                    break
        cc = np.array(sorted(pts), float)
        zeros.append((cc, np.array([pts[int(c)] for c in cc])))
    slopes = []
    for cc, rr in zeros:
        if cc[-1] - cc[0] >= 0.6 * (b1 - b0) and len(cc) >= 0.3 * (b1 - b0):
            slopes.append(float(np.polyfit(cc, rr, 1)[0]))
    if len(slopes) < 2:
        raise ValueError("fewer than two zero lines run the whole width")
    g["zeros"] = zeros
    g["tilts"] = slopes
    g["tilt"] = float(np.median(slopes))
    g["tilt_spread"] = (max(slopes) - min(slopes)) / 2


def zero_at(g, k, col):
    """Row of the zero line of record k in a column, and how far the column is beyond the followed line."""
    cc, rr = g["zeros"][k]
    if col < cc[0] or col > cc[-1]:
        end = cc[0] if col < cc[0] else cc[-1]
        sel = np.abs(cc - end) <= 200
        base = float(np.median(rr[sel])) + g["tilt"] * (end - float(np.median(cc[sel])))
        return base + g["tilt"] * (col - end), abs(col - end)
    sel = np.abs(cc - col) <= 200
    if sel.sum() >= 20:
        co = np.polyfit(cc[sel], rr[sel], 1) if cc[sel].max() - cc[sel].min() >= 100 else [0.0, float(np.median(rr[sel]))]
        return float(np.polyval(co, col)), 0.0
    return float(np.interp(col, cc, rr)), float(np.min(np.abs(cc - col)))


def _scales(g):
    ink = g["ink"]
    b1 = g["bar"][1]
    Hh, W = ink.shape
    right = ink[:, b1 + 20:]
    # the brackets: vertical strokes taller than 150 px, with an arm at each end
    runs = sorted(((a, b, c) for c in range(right.shape[1]) for a, b in _runs(right[:, c]) if b - a + 1 >= 150))
    tall = []
    for a, b, c in runs:
        if tall and a <= max(s[2] for s in tall[-1]):
            tall[-1].append((c, a, b))
        else:
            tall.append([(c, a, b)])
    br = []
    for st in tall:
        a, b = min(s[1] for s in st), max(s[2] for s in st)
        c0 = min(s[0] for s in st)
        # the arms: runs of ink in a column a little left of the stroke, at its two ends
        arms = [(p, q) for p, q in _runs(right[:, max(0, c0 - 25)]) if THIN[0] <= q - p + 1 <= THIN[1] and a - 5 <= p and q <= b + 5]
        if len(arms) != 2:
            raise ValueError(f"bracket at rows {a}-{b}: expected two arms, found {arms}")
        top, bot = [(p + q) / 2 + 0.5 for p, q in arms]
        thick = float(np.mean([q - p + 1 for p, q in arms]))
        if br and abs(br[-1]["top"] - top) < 50:
            continue
        br.append(dict(top=top, bot=bot, px=bot - top, rel=thick / 2 / (bot - top)))
    if len(br) != 3:
        raise ValueError(f"expected three scale brackets, found {br}")
    for q, v in zip(br, BRACKETS):
        q["value"] = v
        q["ppu"] = q["px"] / v
    # the level strokes that close off the groups: thin runs of rows whose ink right of the bar is longer than 300 px
    ln = np.array([D._longest_run(right[r])[0] for r in range(Hh)])
    seps = [(a + b) / 2 + 0.5 for a, b in H._bands(ln >= 300) if b - a + 1 <= THIN[1]]
    if len(seps) != 3:
        raise ValueError(f"expected three level strokes right of the records, found {seps}")
    g["brackets"], g["seps"] = br, seps
    scale = []
    for k in range(12):
        z, _ = zero_at(g, k, b1)
        grp = int(np.searchsorted(seps, z))
        inside = [q for q in br if int(np.searchsorted(seps, (q["top"] + q["bot"]) / 2)) == grp]
        if grp > 2 or len(inside) != 1:
            raise ValueError(f"record {RECORDS[k]}: no single bracket in its group")
        scale.append(inside[0])
    g["scale"] = scale


def geometry(image):
    g = {"ink": H.ink_mask(image)}
    _time_axis(g)
    _labels(g)
    _circles(g)
    _lean(g)
    _assign(g)
    _zero_lines(g)
    _scales(g)
    return g


def points(image, rec):
    g = geometry(image)
    k = RECORDS.index(rec)
    sc = g["scale"][k]
    out = []
    for q in sorted((q for q in g["circles"] if q["rec"] == rec), key=lambda q: q["col"]):
        col, row = q["col"], q["row"]
        t = round(float(g["x"].to_value(col - g["lean"] * (row - g["bar_row"]))), 3)
        tv = float(g["x"].to_value(col))
        if not q["sure"]:
            out.append({"x": t, "y": None, "note": "a circle not given to a record: " + q["why"]})
            continue
        z, far = zero_at(g, k, col)
        h = HOLE_PX + q["lack"] + ZERO_PX + g["tilt_spread"] * far
        h = float(h)
        y = float((z - row) / sc["ppu"])
        e = float(h / sc["ppu"] + abs(y) * sc["rel"])
        note = "open circle, centre of its paper hole%s; t along the lean of the columns of circles; vertically above the time bar it stands at %.3f msec" % (
            " (a small hole: wider interval)" if q["lack"] >= 2 else "", tv)
        if far > 0:
            note += "; zero line continued %.0f px beyond where it is drawn apart" % far
        out.append({"x": t, "y": y, "lo": y - e, "hi": y + e, "px": [col, row], "px_lo": row - h, "px_hi": row + h, "note": note})
    return out
