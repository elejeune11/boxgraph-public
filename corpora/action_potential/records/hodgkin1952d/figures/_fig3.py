"""Fig. 3 (p. 9): rise of the potassium conductance of axon 17 on twelve depolarizations, records A
(top) to L (bottom), each drawn on its own zero; open circles (measured) and the smooth curve of
eqn. (11).

Everything is found in the crop:

Time axis. The lowest long horizontal line is the time bar; its upward tick marks are matched to
the printed labels 1 ... 11 msec. The label 0 stands under the vertical line the ordinate pieces
are drawn on; that line is not used in the fit and its distance from the fitted t = 0 is reported
(`x0_off_px`).

Ordinates. The ordinate is drawn in pieces on one vertical line, one piece per record: each piece
ends below in a horizontal stub about three times as long as a tick, the zero of that record (the
stub of record A carries the printed label 0). The pieces are the ink runs of the vertical line;
the stub of a piece is the band of rows at its lower end whose ink runs unbroken from the line
for at least `STUB` pixels. The thirteenth piece, the lowest, belongs to the time bar.
- Scale of records A to J: the tick marks of piece A, one per m.mho/cm2, matched to 0 (the stub),
  1, 2 ... 21 (labels 0, 5, 10, 15, 20 are printed against the longer marks); the legend says the
  ordinate scale is the same in the upper ten curves, so each of B to J has this scale on its own
  stub.
- Scale of records K and L: piece K has the stub (label 0) and one tick (label 1, its uppermost
  mark); L has the same
  scale on its own stub (legend: increased fourfold in the lower two curves; the ratio of the two
  scales found is reported, `k_ratio`, and is not used).

Curve. The stubs and tick marks are erased (bands of rows no thicker than a drawn line whose ink
runs from the ordinate line for 25 to 330 px; the start of a curve that leaves the line level
goes with them, up to its first circle). Circles are found by filling holes and opening with a disk wider than the drawn line, and
erased (grown by a few pixels). In the column of t = SEED msec, where no circle or lettering
stands, the curve runs between the top of the ordinate line and the time bar are the twelve curves, A to
L from the top. Each is followed both ways column by column (`follow`) and read through a local
parabola of its clean columns (`read_path`). The 95% interval is the half-height of the line as
a column cuts it + twice the rms residual of the local fit + 0.5 px + |slope| x (time misfit +
distance to the nearest clean column) + ordinate misfit (the tick misfit of piece A, or 1.5 px
for the two-mark scale of K and L) + the half-thickness of the record's stub (its zero).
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
STUB = 130          # px at 1200 dpi: a stub is 160-260 px long, the longest tick ~110
TICK = (25, 150)    # length range of a tick mark, px
SEED = 10.0         # msec: a column clear of circles and lettering
XL = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11]
YL_A = list(range(0, 22))


class Cal:
    pass


def _run_right(row, c):
    n = 0
    while c + n < len(row) and row[c + n]:
        n += 1
    return n


def geometry(image):
    """Time axis, the ordinate line, its thirteen pieces and their stubs, the two scales."""
    ink = H.ink_mask(image)
    Hh, W = ink.shape
    g = {"ink": ink}
    # the time bar: the lowest band of rows with an ink run longer than half the crop
    rl = np.array([D._longest_run(ink[r])[0] for r in range(Hh)])
    r0, r1 = H._bands(rl >= 0.5 * W)[-1]
    g["xband"] = (r0, r1)
    # the ordinate line: the leftmost band of columns that hold ink in more than half the rows above the time bar
    frac = ink[:r0].mean(axis=0)
    c0, c1 = H._bands(frac >= 0.5)[0]
    g["yband"] = (c0, c1)
    # ticks of the time bar, pointing up
    above = {c: H._run_from(ink[:r0, c][::-1]) for c in range(c1 + 40, W)}
    xc = H._groups(sorted(c for c, n in above.items() if TICK[0] <= n <= 400), 40)
    xt = H._subset(xc, XL)
    g["x"] = D.Axis("linear", list(zip(xt, XL)))
    g["xmis"] = max(g["x"].residual_px, 0.5)
    g["x0_off_px"] = (c0 + c1) / 2 + 0.5 - g["x"].to_pixel(0.0)
    # pieces of the ordinate line: rows where the line's columns are all ink
    on = ink[:, c0:c1 + 1].mean(axis=1) >= 0.6
    pieces = [p for p in H._bands(on) if p[1] - p[0] >= 60]
    g["pieces"] = pieces
    # the stub of each piece: rows near its lower end with a long unbroken run to the right
    stubs = []
    for (a, b) in pieces:
        rows = [r for r in range(max(a, b - 40), min(Hh, b + 12)) if _run_right(ink[r], c1 + 1) >= STUB]
        bands = H._bands([r in rows for r in range(Hh)]) if rows else []
        stubs.append(bands[-1] if bands else None)
    g["stubs"] = stubs
    return g


def scales(g):
    """Pixels per m.mho/cm2 of records A-J (ticks of piece A) and of K, L (stub and tick of piece K)."""
    ink = g["ink"]
    c0, c1 = g["yband"]

    def ticks(piece, stub):
        a = piece[0]
        b = stub[0] - 6
        ln = {r: H._run_from(ink[r, c1 + 1:]) for r in range(a, b)}
        return H._groups(sorted(r for r, n in ln.items() if TICK[0] <= n <= TICK[1]), 40)

    pa, sa = g["pieces"][0], g["stubs"][0]
    zero_a = (sa[0] + sa[1]) / 2 + 0.5
    ya = sorted(ticks(pa, sa) + [zero_a], reverse=True)
    yt = sorted(H._subset(ya, YL_A[::-1], zero_a), reverse=True)
    axis_a = D.Axis("linear", list(zip(yt, YL_A)))
    g["ticks_A"] = yt
    g["ymis_A"] = max(axis_a.residual_px, 0.5)
    g["px_per_unit_A"] = (yt[0] - yt[-1]) / (YL_A[-1] - YL_A[0])
    pk, sk = g["pieces"][10], g["stubs"][10]
    tk = ticks(pk, sk)
    zero_k = (sk[0] + sk[1]) / 2 + 0.5
    g["ticks_K"] = tk
    if not tk:
        raise ValueError("piece K: no tick found for the label 1")
    g["px_per_unit_K"] = zero_k - min(tk)   # the uppermost mark; the curve leaving the line lower down also reads as one
    g["k_ratio"] = g["px_per_unit_K"] / g["px_per_unit_A"]
    return g


def calibration(g, rec):
    k = RECORDS.index(rec)
    s = g["stubs"][k]
    zero = (s[0] + s[1]) / 2 + 0.5
    ppu = g["px_per_unit_K"] if rec in "KL" else g["px_per_unit_A"]
    cal = Cal()
    cal.ink = g["ink"]
    cal.x = g["x"]
    cal.y = D.Axis("linear", [(zero, 0.0), (zero - ppu, 1.0)])
    cal.xmis = g["xmis"]
    cal.ymis = (1.5 if rec in "KL" else g["ymis_A"]) + (s[1] - s[0] + 1) / 2
    cal.g = g
    return cal


def line_mask(g, radius=17, min_area=800, grow=4):
    """Ink right of the ordinate line and above the time bar, without the circles."""
    m = g["ink"].copy()
    r0, _ = g["xband"]
    _, c1 = g["yband"]
    m[r0 - 160:, :] = False       # the time bar and its ticks
    m[:, :c1 + 4] = False
    # the stubs and the tick marks of the ordinate pieces: every band of rows, no thicker than a
    # drawn line, whose ink runs from the ordinate line for the length of a tick or a stub
    Hh = m.shape[0]
    ln = np.array([_run_right(m[r], c1 + 4) for r in range(Hh)])
    for a, b in H._bands(ln >= TICK[0]):
        if b - a + 1 <= 26 and ln[a:b + 1].max() <= 330:
            m[max(0, a - 3):b + 4, c1 + 4:c1 + 4 + int(ln[a:b + 1].max()) + 3] = False
    filled = ndi.binary_fill_holes(m)
    # opening with a disk of `radius`, by two distance transforms
    core = ndi.distance_transform_edt(filled) > radius
    opened = ndi.distance_transform_edt(~core) <= radius
    lab, n = ndi.label(opened)
    if n:
        area = ndi.sum(opened, lab, index=np.arange(1, n + 1))
        sel = np.isin(lab, np.nonzero(area >= min_area)[0] + 1)
        m[ndi.distance_transform_edt(~sel) <= grow] = False
    return m


def _col_runs(mask, c):
    v = np.flatnonzero(np.diff(np.concatenate(([0], mask[:, c].astype(np.int8), [0]))))
    return [(int(a), int(b) - 1) for a, b in zip(v[0::2], v[1::2])]


def seeds(g, mask):
    """Rows of the curve runs in the column of t = SEED, top to bottom, and the line thickness."""
    col = int(g["x"].to_pixel(SEED))
    top = g["pieces"][0][0]      # nothing of the figure stands above the top of the ordinate line
    rr = [(a, b) for a, b in _col_runs(mask, col) if 6 <= b - a + 1 <= 40 and a > top]
    thick = float(np.median([b - a + 1 for a, b in rr])) if rr else 0.0
    return col, [(a + b) / 2 + 0.5 for a, b in rr], thick


def follow(mask, c_from, c_to, row, thick, history=70, max_gap=140):
    """Follow one line from (c_from, row) to c_to, column by column. The row is predicted by a
    straight line (a parabola once 40 columns are known) through the accepted centres of the last
    `history` columns; the run nearest the prediction is accepted if its centre is within one
    line thickness (+ the slope) of it and it is no taller than the line cut upright at the
    predicted slope (x 1.8, + 5 px), the thickness of the line being the median over the last 40
    accepted columns (the drawn line is thicker in the bends). Columns where the line is hidden (an
    erased circle) or merged with something else (a tick, a stub, another curve: too tall) are
    passed over, for at most `max_gap` columns. Returns column -> (centre, half run)."""
    step = 1 if c_to >= c_from else -1
    acc = [(c_from, row, thick / 2)]
    perp = [thick]
    path = {}
    c = c_from
    while (c_to - c) * step >= 0:
        rec = [p for p in acc[-history:] if abs(p[0] - c) <= history + max_gap]
        xs = np.array([p[0] for p in rec], float)
        ys = np.array([p[1] for p in rec], float)
        if len(rec) >= 40 and abs(c - acc[-1][0]) <= 12:
            co = np.polyfit(xs - c, ys, 2)
        elif len(rec) >= 6:
            co = np.polyfit(xs - c, ys, 1)
        else:
            co = [0.0, float(ys[-1])]
        pred, slope = float(co[-1]), float(co[-2])
        if abs(c - acc[-1][0]) > max_gap:
            break
        th = float(np.median(perp[-40:]))
        stretch = (1 + slope * slope) ** 0.5
        best = None
        for a, b in _col_runs(mask, c):
            ctr = (a + b) / 2 + 0.5
            if abs(ctr - pred) <= th + abs(slope) * 2 + 0.03 * abs(c - acc[-1][0]) * (1 + abs(slope)) \
                    and 0.4 * th <= b - a + 1 <= 1.8 * th * stretch + 5:
                if best is None or abs(ctr - pred) < abs(best[0] - pred):
                    best = (ctr, (b - a + 1) / 2)
        if best is not None:
            acc.append((c, best[0], best[1]))
            perp.append(2 * best[1] / stretch)
            path[c] = best
        c += step
    return path


def read_path(cal, path, at, window=45, stretch=30):
    """The value at x from a parabola through the accepted centres within +-window columns
    (centres farther than 4 px + twice the rms from it dropped, three times). Read only where x
    stands in (or within 3 columns of) an unbroken stretch of at least `stretch` accepted columns
    (holes of up to 2 columns allowed): between two circles that touch the curve less than that
    is left, and what is found there may be a piece of a circle."""
    cols = np.array(sorted(path), float)
    rows = np.array([path[int(c)][0] for c in cols], float)
    half = np.array([path[int(c)][1] for c in cols], float)
    brk = np.flatnonzero(np.diff(cols) > 3)
    starts = np.concatenate(([0], brk + 1))
    ends = np.concatenate((brk, [len(cols) - 1]))
    spans = [(cols[i], cols[j]) for i, j in zip(starts, ends) if cols[j] - cols[i] + 1 >= stretch]
    out = []
    for xv in at:
        pc = cal.x.to_pixel(xv)
        sp = [q for q in spans if q[0] - 3 <= pc <= q[1] + 3]
        if not sp:
            out.append({"x": xv, "y": None, "note": "the line is hidden or merged here (circles, ticks, the zero stub or "
                        "another curve): no unbroken stretch of %d clean columns at this time" % stretch})
            continue
        sel = (np.abs(cols - pc) <= window) & (cols >= sp[0][0]) & (cols <= sp[0][1])
        cc, rr, hh = cols[sel], rows[sel], half[sel]
        keep = np.ones(len(cc), bool)
        for _ in range(3):
            co = np.polyfit(cc[keep] - pc, rr[keep], 2)
            res = rr - np.polyval(co, cc - pc)
            new = np.abs(res) <= 4 + 2 * float(np.sqrt(np.mean(res[keep] ** 2)))
            if new.sum() < 10:
                break
            keep = new
        co = np.polyfit(cc[keep] - pc, rr[keep], 2)
        res = rr[keep] - np.polyval(co, cc[keep] - pc)
        centre, slope = float(co[2]), abs(float(co[1]))
        gap = float(np.min(np.abs(cc[keep] - pc)))
        h = float(np.median(hh[keep])) + 2 * float(np.sqrt(np.mean(res ** 2))) + 0.5 + slope * (cal.xmis + gap) + cal.ymis
        y = cal.y.to_value(centre)
        lo, hi = sorted((cal.y.to_value(centre - h), cal.y.to_value(centre + h)))
        out.append({"x": xv, "y": y, "lo": lo, "hi": hi, "px": [pc, centre],
                    "px_lo": centre - h, "px_hi": centre + h, "note": ""})
    return out


def prepare(image):
    g = scales(geometry(image))
    if len(g["pieces"]) != 13 or any(st is None for st in g["stubs"][:12]):
        raise ValueError(f"expected 13 pieces of the ordinate line with stubs, found {g['pieces']} / {g['stubs']}")
    mask = line_mask(g)
    col, rr, thick = seeds(g, mask)
    if len(rr) != 12:
        raise ValueError(f"expected twelve curves in the column of t = {SEED} msec, found {len(rr)}: {rr}")
    return g, mask, col, rr, thick


def trace(image, rec, prep=None):
    g, mask, col, rr, thick = prep or prepare(image)
    cal = calibration(g, rec)
    row = rr[RECORDS.index(rec)]
    _, c1 = g["yband"]
    path = follow(mask, col, c1 + 5, row, thick)
    path.update(follow(mask, col, int(g["x"].to_pixel(10.4)), row, thick))
    return cal, path


def curve(image, at, rec):
    cal, path = trace(image, rec)
    return read_path(cal, path, [float(a) for a in at])
