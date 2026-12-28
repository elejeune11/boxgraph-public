"""Fig. 7 (p. 11): the measured currents (dots), panel A (activation) and panel B (tails).

Scales: each panel's L of two bars (200 pA and 1 ms; 50 pA and 1 ms). Zero current is the dashed line,
fitted as a straight line over the panel (it is slightly tilted). Zero time is not marked. A: where the
fitted lines leave the dashed line together. B: where the lines drop from the end of the pulse.

Dots: the dots of a panel stand on one column grid (equal sampling), fitted here to the isolated dots. An
opening by a disk removes the thin fitted lines. On a grid column, a run of ink as tall as one dot is one dot,
free of the others: its middle is the reading. Taller runs (dots of two records, or a dot on the dashed line)
are not read.

Records are told apart by their order on a column. Panel A has five records of dots, the legend names four
potentials: the fifth (fastest to peak, third largest) is not read; see figures.md.
"""
import numpy as np
from scipy import ndimage as nd

SPLIT = 3800            # column between the panels in the crop
FIRST = 4               # clear dots read one after the other at the start of a record
LATER_A = [0.6, 0.8, 1.0, 1.5, 2.0, 2.5, 3.0, 4.0, 5.0, 5.9]      # then the clear dot nearest these (ms)
LATER_B = [0.25, 0.3, 0.35, 0.4, 0.5, 0.6, 0.7, 0.8, 0.98]


def _runs(v):
    d = np.diff(np.concatenate([[0], v.astype(int), [0]]))
    return list(zip(np.flatnonzero(d == 1), np.flatnonzero(d == -1) - 1))


def _bars(lab, objs, c0, c1):
    """Pixels of the vertical and the horizontal bar of the panel's L, and half a pen width (its uncertainty)."""
    best = None
    for i, (r, c) in enumerate(objs, 1):
        w, h = c.stop - c.start, r.stop - r.start
        if c0 <= c.start < c1 and r.start > 1800 and w > 400 and h > 300:
            m = lab[r, c] == i
            if m.mean() < 0.1:
                best = m
    if best is None:
        raise ValueError("scale bars not found")
    vert = np.median([_runs(row)[-1] for row in best[40:250]], axis=0)
    horiz = np.median([_runs(col)[-1] for col in best.T[40:350]], axis=0)
    pen = float(vert[1] - vert[0] + 1)
    return horiz.mean() - pen / 4, vert.mean() - pen / 4, pen / 2


def _zero_line(ink, c0, c1):
    """The dashed line: straight line through the middles of the dashes, away from dots."""
    band = ink[:400, c0:c1]
    lab, _ = nd.label(band)
    pts = []
    for i, (r, c) in enumerate(nd.find_objects(lab), 1):
        if 70 < c.stop - c.start < 110 and 12 < r.stop - r.start < 34:
            pts.append(((c.start + c.stop - 1) / 2 + c0, (r.start + r.stop - 1) / 2))
    pts = np.array(pts)
    pts = pts[np.abs(pts[:, 1] - np.median(pts[:, 1])) < 25]
    fit = np.polyfit(pts[:, 0], pts[:, 1], 1)
    return fit, float(np.std(pts[:, 1] - np.polyval(fit, pts[:, 0]))), len(pts)


def _grid(dots, lo, hi):
    """Spacing and phase of the dot columns, from the isolated dots; and the misfit in px."""
    lab, _ = nd.label(dots)
    xs, size = [], []
    for i, (r, c) in enumerate(nd.find_objects(lab), 1):
        w, h = c.stop - c.start, r.stop - r.start
        if lo < c.start < hi and 26 <= w <= 46 and 26 <= h <= 46 and r.start < 2150:
            xs.append((c.start + c.stop - 1) / 2)
            size.append(h)
    xs = np.array(xs)
    best = max(np.arange(30.0, 36.0, 0.01), key=lambda s: abs(np.exp(2j * np.pi * xs / s).mean()))
    n = np.round((xs - xs.min()) / best)
    s, x0 = np.polyfit(n, xs, 1)
    return s, x0, float(np.std(xs - (x0 + s * n))), float(np.median(size)), len(xs)


def _columns(dots, s, x0, lo, hi, size):
    """For each grid column: (column, [(middle row, clear?)...] from the top)."""
    out = []
    for n in range(int(np.ceil((lo - x0) / s)), int((hi - x0) / s) + 1):
        c = x0 + s * n
        k = int(round(c))
        got = []
        for a, b in _runs(np.median(dots[:2150, k - 2:k + 3], axis=1) > 0.5):
            h = b - a + 1
            if h >= 0.6 * size:
                got.append(((a + b) / 2, abs(h - size) <= 0.2 * size))
        out.append((c, got))
    return out


def _panel(ink, dots, c0, c1, pA, kind):
    lab, _ = nd.label(ink, np.ones((3, 3)))
    px_i, px_t, pen = _bars(lab, nd.find_objects(lab), c0, c1)
    zfit, zmis, nz = _zero_line(ink, c0, c1)

    def zero(c):
        return float(np.polyval(zfit, c))

    if kind == "A":
        # below the dashed line the leftmost ink is the lines' common start
        c = next(c for c in range(c0 + 100, c1) if ink[int(zero(c)) + 16:int(zero(c)) + 60, c].sum() >= 8)
        t0, dt = float(c), 0.07
        s, x0, gmis, size, ng = _grid(dots, c + 30, c1)
        end = c + 6.1 * px_t
    else:
        # the bundle of lines falling from the end of the pulse: its left edge just below the dots of the pulse
        rows = range(1100, 1160)
        t0 = float(np.median([_first_line(ink[r], 6000, 6400) for r in rows]))
        dt = 0.02
        s, x0, gmis, size, ng = _grid(dots, t0 + 60, c1)
        end = t0 + 1.02 * px_t
    cols = _columns(dots, s, x0, t0 + (40 if kind == "A" else 80), end, size)
    recs = _assign_a(cols) if kind == "A" else _assign_b(cols)
    info = (f"bars {px_i:.0f} px = {pA} pA, {px_t:.0f} px = 1 ms; dot grid {s:.2f} px, misfit {gmis:.1f} px ({ng} dots); "
            f"zero line misfit {zmis:.1f} px ({nz} dashes)")
    out = []
    for name, pts in recs.items():
        ts = np.array([(c - t0) / px_t for c, _ in pts])
        pick = list(range(min(FIRST, len(pts))))
        for t in (LATER_A if kind == "A" else LATER_B):
            j = int(np.argmin(np.abs(ts - t)))
            if j not in pick and abs(ts[j] - t) < (0.13 if kind == "A" else 0.03) and j > pick[-1]:
                pick.append(j)
        for j in pick:
            c, r = pts[j]
            d = r - zero(c)
            half = float(np.sqrt((0.1 * size) ** 2 + (2 * zmis) ** 2 + 2.0 ** 2 + (pen / px_i * d) ** 2))
            y = -d * pA / px_i
            out.append({"x": round(float(ts[j]), 4), "y": round(float(y), 3),
                        "lo": round(float(y - half * pA / px_i), 3), "hi": round(float(y + half * pA / px_i), 3),
                        "px": [float(c), float(r)], "px_lo": float(r - half), "px_hi": float(r + half),
                        "note": f"{name}; t +/- {dt:.2f} ms (zero); {info}"})
    return out


def _first_line(row, a, b):
    """The left edge of the first ink in a row between two columns."""
    return a + int(np.flatnonzero(row[a:b])[0])


def _assign_a(cols):
    names = ["A, -48 mV", "A, -38 mV", "A, -18 mV", "A, +2 mV"]
    recs = {n: [] for n in names}

    def add(i, c, run):
        if run[1]:
            recs[names[i]].append((c, run[0]))

    crossed = False   # -18 and +2 mV: +2 is the larger before they cross, -18 after
    met = False
    for k, (c, runs) in enumerate(cols):
        if k <= 2:                                # from the bottom: the fifth record, +2, -18
            if len(runs) >= 3:
                add(2, c, runs[-3])
                add(3, c, runs[-2])
            continue
        if len(runs) == 4 and k > 12:
            met = True                            # the two lowest records share one run
        if len(runs) == 5 and met and k > 23:
            crossed = True
        if len(runs) >= 4:
            add(0, c, runs[0])
        if len(runs) >= 4:
            add(1, c, runs[1])
        if len(runs) == 5:
            if k <= 6:                            # -48, -38, -18, fifth, +2
                add(2, c, runs[2])
                add(3, c, runs[4])
            elif not crossed and not met:         # -48, -38, fifth, -18, +2
                add(2, c, runs[3])
                add(3, c, runs[4])
            elif crossed:                         # -48, -38, fifth, +2, -18
                add(3, c, runs[3])
                add(2, c, runs[4])
        elif len(runs) == 4 and k <= 12:          # the fifth and -18 mV cross; +2 is below both
            add(3, c, runs[-1])
    return recs


def _assign_b(cols):
    names = ["B, -98 mV", "B, -78 mV", "B, -58 mV", "B, -38 mV", "B, -28 mV"]
    recs = {n: [] for n in names}
    for k, (c, runs) in enumerate(cols):
        if k == 1:
            # first dots after the step, still in the order of the driving force: -28 the smallest; the two
            # largest (-78, -98) share one run
            if len(runs) == 4:
                for i, run in zip((4, 3, 2), runs):
                    if run[1]:
                        recs[names[i]].append((c, run[0]))
            continue
        if k < 3:
            continue
        for i, run in enumerate(runs):
            # the records cross: -98 is above the others from column 3, -78 next from 4, -58 next from 5; -38 and -28 where all five are apart
            if i < 3 and k >= 3 + i and run[1] and (len(runs) == 5 or k < 12):
                recs[names[i]].append((c, run[0]))
            if i >= 3 and len(runs) == 5 and k >= 6 and run[1]:
                recs[names[i]].append((c, run[0]))
        if len(runs) in (3, 4) and k >= 12:       # -98 and -78 merge near zero: count from the bottom
            for i, run in zip((4, 3, 2), runs[::-1]):
                if run[1]:
                    recs[names[i]].append((c, run[0]))
    return recs


def read(image, at):
    gray = np.asarray(image, float)[..., :3].mean(axis=2)
    ink = gray < 160
    y, x = np.ogrid[-9:10, -9:10]
    dots = nd.binary_opening(ink, structure=x * x + y * y <= 81)
    return _panel(ink, dots, 0, SPLIT, 200.0, "A") + _panel(ink, dots, SPLIT, ink.shape[1], 50.0, "B")
