"""Fig. 8 (p. 14): sodium (a) and potassium (b) conductance against time, axon 20, one trace per
clamp V, each trace drawn on its own zero. The crop holds both panels.

Calibration, from the image only.
  * Time axes: the two long horizontal dark runs at the bottom (a on the left, b on the right). Each
    carries upward ticks on a regular grid of 0.5 ms (the labels 0, 1, ..., 6 msec sit on every
    second tick); the left-most tick, at the start of the axis, is 0 ms.
  * Conductance: the one vertical bar at least 250 px tall (the scale bar of panel b, labelled
    0, 10, 20, 30 mmho/cm2). Its ticks (rows where the dark run right of the bar is at least
    12 px) are matched bottom to top to 0, 10, 20, 30; px per mmho/cm2 from a straight fit (misfit =
    largest residual). Panel a has no bar of its own: the same scale is assumed for it (see
    figures.md and the question q_fig8a_scale).
  * Zero of each trace. Panel b: the short stub drawn before t = 0 (the column 0.15 ms before the
    axis start), one per trace, top to bottom. Panel a: the long horizontal line drawn at each
    trace's label, found as the rows with a horizontal dark run of at least 400 px in panel a's
    time range; one per trace, top to bottom.
Traces are followed column by column from t = 0.1 ms (b) or from their start (a), taking the dark
run nearest the row extrapolated from the last 12 columns. A value is (zero row - curve row) times
mmho per px. Interval: 2 px for the middle of the line, 2 px for the zero row, plus the scale misfit
times the value's share of the bar.
"""
import numpy as np


def group(idx, gap=1):
    out = []
    for c in idx:
        if out and c - out[-1][-1] <= gap:
            out[-1].append(c)
        else:
            out.append([c])
    return out


def runs(col):
    return [(g[0], g[-1]) for g in group(list(np.nonzero(col)[0]))]


def calibrate(image, bar_half=1, bar_top=30.0):
    """bar_half: the half of the crop that holds the scale bar (0 left, 1 right); bar_top: the label
    at the top of the bar. The bar's ticks are spaced evenly from 0 (bottom) to bar_top (top)."""
    dark = image.astype(float).mean(axis=2) < 128
    H, W = dark.shape
    # time axes: rows in the bottom fifth with a horizontal run over 1200 px
    axes = []
    for r in range(int(0.8 * H), H):
        for a, b in runs(dark[r]):
            if b - a > 1200:
                axes.append((r, a, b))
    segs = {}
    for r, a, b in axes:
        key = 0 if a < W / 2 else 1
        segs.setdefault(key, []).append((r, a, b))
    taxes = []
    for key in sorted(segs):
        rows = [q[0] for q in segs[key]]
        r0 = min(rows)
        a = int(np.median([q[1] for q in segs[key]]))
        b = int(np.median([q[2] for q in segs[key]]))
        tick = [c for c in range(a - 5, b + 6) if dark[r0 - 20:r0 - 6, c].all()]
        tg = np.array([float(np.mean(g)) for g in group(tick) if 3 <= len(g) <= 30])
        d = np.diff(tg)
        step = float(np.median(d[d > 40]))
        k = np.round((tg - tg[0]) / step)
        ok = np.abs(tg - tg[0] - k * step) < 0.1 * step
        t = 0.5 * k[ok]
        at, bt = np.polyfit(tg[ok], t, 1)
        mis = float(np.max(np.abs(np.polyval([at, bt], tg[ok]) - t)) / abs(at))
        taxes.append({"row": r0, "a": a, "b": b, "at": float(at), "bt": float(bt), "mis": mis, "n": int(ok.sum())})
    # scale bar
    best = None
    for c in (range(W // 2, W) if bar_half else range(0, W // 2)):
        for a, b in runs(dark[:int(0.92 * H), c]):
            if b - a >= 250 and (best is None or b - a > best[2] - best[1]):
                best = (c, a, b)
    bc, ba, bb = best
    cols = [c for c in range(bc - 30, bc + 30) if dark[ba + 5:bb - 5, c].all()]
    c1 = max(cols)
    tr = [r for r in range(ba - 3, bb + 4) if dark[r, c1 + 1:c1 + 13].all()]
    tg = sorted(float(np.mean(g)) for g in group(tr) if 2 <= len(g) <= 25)
    # top to bottom: bar_top ... 0, evenly spaced (Fig. 8: 30, 20, 10, 0)
    vals = [bar_top - bar_top * i / (len(tg) - 1) for i in range(len(tg))]
    sg, sb = np.polyfit(tg, vals, 1)
    smis = float(np.max(np.abs(np.polyval([sg, sb], tg) - np.array(vals))) / abs(sg))
    return {"dark": dark, "taxes": taxes, "bar": (c1, ba, bb), "per_px": float(-sg), "smis": smis, "nticks": len(tg),
            "bar_top": bar_top}


def col_of(ax, t):
    return (t - ax["bt"]) / ax["at"]


def follow(dark, c_start, r_start, c_end, max_gap=40):
    """Rows of the curve from c_start to c_end, following the run nearest the extrapolated row."""
    H = dark.shape[0]
    pts = {}
    hist = [(c_start, float(r_start))]
    gap = 0
    for c in range(c_start, c_end + 1):
        if len(hist) >= 6:
            q = hist[-12:]
            sl = np.polyfit([p[0] for p in q], [p[1] for p in q], 1)[0]
        else:
            sl = 0.0
        pred = hist[-1][1] + sl * (c - hist[-1][0])
        cand = [(a, b) for a, b in runs(dark[:, c]) if b - a <= 60]
        if not cand:
            gap += 1
            if gap > max_gap:
                break
            continue
        a, b = min(cand, key=lambda q: abs(0.5 * (q[0] + q[1]) - pred))
        if abs(0.5 * (a + b) - pred) > 25 + 2 * gap:
            gap += 1
            if gap > max_gap:
                break
            continue
        gap = 0
        m = 0.5 * (a + b)
        pts[c] = m
        hist.append((c, m))
    return pts


def b_zeros(cal, panel=1):
    ax = cal["taxes"][panel]
    c = int(round(col_of(ax, -0.15)))
    z = [0.5 * (a + b) for a, b in runs(cal["dark"][:ax["row"] - 40, c]) if b - a <= 30]
    # the stubs are evenly spaced from the top; stop at the first gap that breaks the spacing
    # (below the traces the column can cross label text)
    out = z[:2]
    for r in z[2:]:
        g0 = out[1] - out[0]
        if 0.8 * g0 <= r - out[-1] <= 1.25 * g0:
            out.append(r)
        else:
            break
    return out


def a_zeros(cal):
    ax = cal["taxes"][0]
    c0, c1 = int(col_of(ax, 0.0)), int(col_of(ax, 6.0))
    rows = []
    for r in range(0, ax["row"] - 40):
        rr = runs(cal["dark"][r, c0:c1])
        if rr and max(b - a for a, b in rr) >= 400:
            rows.append(r)
    return [float(np.mean(g)) for g in group(rows) if len(g) >= 4]


def _value(cal, zero, row):
    v = (zero - row) * cal["per_px"]
    dpx = 4.0 + cal["smis"] * abs(v) / cal["bar_top"]
    return v, dpx


def trace_b(image, index, at):
    """Panel b, trace number `index` from the top (0-based): gK at the requested times."""
    return trace_stub(image, 1, index, at)


def trace_stub(image, panel, index, at, bar_half=1, bar_top=30.0):
    """A trace drawn from a stub before t = 0 (Fig. 8b, Fig. 6): its value at the requested times,
    counted upward from the stub. panel: 0 left, 1 right."""
    cal = calibrate(image, bar_half, bar_top)
    ax = cal["taxes"][panel]
    zeros = b_zeros(cal, panel)
    z = zeros[index]
    c0 = int(round(col_of(ax, 0.1)))
    # the trace at t = 0.1 ms is the run joined to the stub through the step drawn at t = 0
    from scipy import ndimage as ndi
    lab, _ = ndi.label(cal["dark"])
    cs = int(round(col_of(ax, -0.15)))
    stub_label = lab[int(round(z)), cs]
    near = [q for q in runs(cal["dark"][:, c0]) if lab[q[0], c0] == stub_label] if stub_label else []
    if not near:
        near = [q for q in runs(cal["dark"][:, c0]) if abs(0.5 * (q[0] + q[1]) - z) < 40]
    r0 = 0.5 * sum(min(near, key=lambda q: abs(0.5 * (q[0] + q[1]) - z)))
    pts = follow(cal["dark"], c0, r0, cal["dark"].shape[1] - 1)
    cmax = max(pts)
    out = []
    for a in at:
        t = float(a)
        c = int(round(col_of(ax, t)))
        win = [cc for cc in range(c - 6, c + 7) if cc in pts]
        if c > cmax or len(win) < 5:
            out.append({"x": t, "y": None, "note": "trace not drawn this far"})
            continue
        r = float(np.median([pts[cc] for cc in win]))
        v, dpx = _value(cal, z, r)
        dv = dpx * cal["per_px"]
        out.append({"x": t, "y": float(v), "lo": float(v - dv), "hi": float(v + dv), "px": [float(c), r],
                    "px_lo": r + dpx, "px_hi": r - dpx,
                    "note": "trace %d from the top, zero at its stub (row %.0f); %.4f scale-bar units per px (%d bar ticks, misfit %.1f px); time misfit %.1f px"
                            % (index + 1, z, cal["per_px"], cal["nticks"], cal["smis"], ax["mis"])})
    return out


def peaks_a(image, at):
    """Panel a: the peak of each trace above its own zero line; at = the V labels, top to bottom."""
    cal = calibrate(image)
    ax = cal["taxes"][0]
    zeros = a_zeros(cal)
    dark = cal["dark"]
    out = []
    for i, a in enumerate(at):
        z = zeros[i]
        # the trace starts at its label, at the zero line, just left of t = 0: take the dark run
        # touching the zero row nearest left of the line's start, then follow it rightwards
        cs = int(round(col_of(ax, 0.0)))
        start = None
        for c in range(cs - 5, cs + 80):
            rr = [q for q in runs(dark[:, c]) if q[0] - 8 <= z <= q[1] + 8 and q[1] - q[0] <= 40]
            if rr:
                start = (c, 0.5 * (rr[0][0] + rr[0][1]))
                break
        if start is None:
            out.append({"x": float(a), "y": None, "note": "trace start not found"})
            continue
        pts = follow(dark, start[0], start[1], int(col_of(ax, 2.0)))
        # the hump: the highest point (smallest row) of the traced curve
        cpk = min(pts, key=lambda c: pts[c])
        win = [pts[c] for c in range(cpk - 8, cpk + 9) if c in pts]
        r = float(min(win))
        v, dpx = _value(cal, z, r)
        dv = dpx * cal["per_px"]
        out.append({"x": float(a), "y": float(v), "lo": float(v - dv), "hi": float(v + dv), "px": [float(cpk), r],
                    "px_lo": r + dpx, "px_hi": r - dpx,
                    "note": "peak of trace %d from the top at %.2f ms above its zero line (row %.0f); scale of panel b's bar, %.3f mmho/cm2 per px"
                            % (i + 1, ax["at"] * cpk + ax["bt"], z, cal["per_px"])})
    return out
