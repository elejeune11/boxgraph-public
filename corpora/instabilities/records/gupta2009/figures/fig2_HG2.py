# Fig. 2 (p. 6): deflected shape, amplitude a/r (horizontal axis) against xi (vertical axis).
# Reads one curve family (the Present and ANSYS lines of one boundary condition, drawn on top of each
# other) at the requested xi values: returns x = xi, y = amplitude w/r.
# The curve is picked at seed rows (SEEDS: xi, rank) as the rank-th dark crossing counted from the right
# (crossings narrower than 10 px, fragments of marker outlines, are not counted), then followed row by row
# to the requested xi nearest that seed, choosing the crossing nearest the position extrapolated from the
# last 40 rows. Each requested xi is read on the track of its nearest seed.
import numpy as np

from boxgraph.digitize import Axis, dark_threshold, find_axes

NAME = "H-G2"
# right panel, from the right, at xi = 0.3: H-G1, H-G2, C-G2, C-G1; at xi = 0.75 (right of the legend): 4 curves
SEEDS = [(0.3, 1), (0.6, 1), (0.75, 0)]


def _calibrate(axis_pos, cands, sign, step_value):
    """Ticks: candidates on a regular grid counted from the axis line (value 0); each is matched to the
    printed label at that multiple of the label step (0.1 on xi, 1.0 on a/r)."""
    c = sorted(cands)
    d = np.diff(c)
    s = float(np.median(d[d > 0.5 * np.median(d)]))
    marks = [(axis_pos, 0.0)]
    for p in c:
        k = sign * (p - axis_pos) / s
        if round(k) >= 1 and abs(k - round(k)) < 0.1:
            marks.append((p, round(k) * step_value))
    return Axis("linear", marks)


def _runs(line, gap=2):
    idx = np.flatnonzero(line)
    if idx.size == 0:
        return []
    out, start, prev = [], idx[0], idx[0]
    for i in idx[1:]:
        if i > prev + gap:
            out.append((start, prev))
            start = i
        prev = i
    out.append((start, prev))
    return out


def _track(crossings, seed_r, rank, end_rows):
    cr = sorted([t for t in crossings(seed_r) if t[1] - t[0] + 1 >= 10], key=lambda t: -t[1])
    a, b = cr[rank]
    track = {seed_r: ((a + b) / 2, b - a + 1, False)}
    for end in end_rows:
        step = -1 if end < seed_r else 1
        hist = [(seed_r, (a + b) / 2)]
        r = seed_r
        n_gap = 0
        while r != end:
            r += step
            if len(hist) >= 10:
                hr = np.array([h[0] for h in hist[-40:]], float)
                hp = np.array([h[1] for h in hist[-40:]], float)
                k, c = np.polyfit(hr, hp, 1)
                pred, slope = k * r + c, abs(k)
            else:
                pred, slope = hist[-1][1], 0.0
            win = 20.0 + 6.0 * slope + 2.0 * n_gap  # widens while the curve is lost, so it is found again
            cand = [(abs((p + q) / 2 - pred), p, q) for p, q in crossings(r)
                    if min(abs(p - pred), abs(q - pred), abs((p + q) / 2 - pred)) <= win or p <= pred <= q]
            if not cand:
                track[r] = (pred, None, True)
                n_gap += 1
                continue
            n_gap = 0
            _, p, q = min(cand)
            track[r] = ((p + q) / 2, q - p + 1, False)
            hist.append((r, (p + q) / 2))
    return track


def read(image, at):
    gray = image.astype(float).mean(axis=2)
    dark = gray < dark_threshold(gray)
    fa = find_axes(image)
    xa = _calibrate(fa.y_axis_col, fa.x_candidates, +1, 1.0)
    ya = _calibrate(fa.x_axis_row, fa.y_candidates, -1, 0.1)
    c0 = int(fa.y_axis_col + 6)
    c1 = int(round(xa.to_pixel(5.0) + 40))
    # the legend box: long horizontal dark runs inside the plot other than the x axis
    box_rows = [r for r in range(int(ya.to_pixel(1.0)), int(fa.x_axis_row) - 10)
                if max((b - a for a, b in _runs(dark[r, c0:c1])), default=0) > 0.2 * (c1 - c0)]
    leg = None
    if box_rows:
        r0, r1 = min(box_rows), max(box_rows)
        right = max(b for a, b in _runs(dark[r0, c0:c1]) if b - a > 0.2 * (c1 - c0)) + c0
        leg = (r0 - 3, r1 + 3, right + 4)

    def crossings(r):
        lo = c0
        if leg and leg[0] <= r <= leg[1]:
            lo = leg[2]
        band = dark[max(r - 2, 0):r + 3, lo:c1].any(axis=0)
        return [(a + lo, b + lo) for a, b in _runs(band, gap=6)]  # a hollow marker's outline is one run

    rows = {float(x): int(round(ya.to_pixel(float(x)))) for x in at}
    nearest = {x: min(range(len(SEEDS)), key=lambda i: (abs(SEEDS[i][0] - x), i)) for x in rows}
    tracks = []
    for i, (sx, rank) in enumerate(SEEDS):
        mine = [rows[x] for x in rows if nearest[x] == i]
        sr = int(round(ya.to_pixel(sx)))
        tracks.append(_track(crossings, sr, rank, sorted({min(mine + [sr]), max(mine + [sr])})) if mine else {})
    mis = max(xa.residual_px, 1.0)
    out = []
    for x in at:
        xi = float(x)
        r = rows[xi]
        track = tracks[nearest[xi]]
        widths = [w for _, w, g in track.values() if w is not None]
        typical = float(np.median(widths))
        pos, w, gap = track[r]
        if gap or w is None:
            out.append({"x": xi, "y": None, "note": f"{NAME}: curve hidden (legend or a gap) at this row"})
            continue
        merged = w > 1.8 * typical + 10
        half = (w / 2 if merged else max(typical, w) / 2) + mis
        lo, hi = sorted((xa.to_value(pos - half), xa.to_value(pos + half)))
        note = f"{NAME}: seed xi = {SEEDS[nearest[xi]][0]}; run width {w:.0f} px (typical {typical:.0f})"
        if merged:
            note += "; merged with another curve: interval spans the merged run"
        out.append({"x": xi, "y": xa.to_value(pos), "lo": lo, "hi": hi, "px": [pos, float(r)], "note": note})
    return out
