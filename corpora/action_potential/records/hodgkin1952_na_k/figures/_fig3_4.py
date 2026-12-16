"""Figs. 3 and 4 (p. 5): ionic current density against time, three panels (a, b, c), one trace per
clamp V, each drawn from a short stub before t = 0 that marks its zero. Inward current is drawn
upward (Fig. 1 caption), so a value counted upward from the stub is inward-positive.

Calibration, from the image only.
  * Time axes: the horizontal dark runs over 800 px in the bottom fifth, one per panel, left to
    right. Each carries upward ticks on a 0.5 ms grid (labels 0, 1, ..., 4 msec on every second
    tick); the left-most tick, at the start of the axis, is 0 ms.
  * Current: the longest single-column vertical dark run (at least 150 px) above each panel's axis,
    within the panel's columns, is that panel's scale bar. Its ticks or end caps (rows where the
    dark run beside the bar is at least 12 px) are spaced evenly from 0 (bottom) to the label at
    its top (given per figure: Fig. 4 a and c 2, b 0.4; Fig. 3 one I-shaped bar of 1 mA/cm2 in
    panel a, used for all three panels). px per mA/cm2 from a straight fit; misfit = largest
    residual.
  * Zero of each trace: the short stubs (at most 30 px thick) crossing the column 0.1 ms before the
    axis start, top to bottom, leaving out the scale bar's own caps.
Traces are followed column by column from t = 0.05 ms (the run joined to the stub, or else the
nearest within 40 px), taking the dark run nearest the row extrapolated from the last 12 columns.
Interval: 2 px for the middle of the line, 2 px for the zero row, plus the bar misfit times the
value's share of the bar.
"""
import importlib.util
import os

import numpy as np
from scipy import ndimage as ndi

_s = importlib.util.spec_from_file_location("_fig8", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig8.py"))
_f8 = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f8)
group, runs, follow = _f8.group, _f8.runs, _f8.follow


def calibrate(image, bar_tops):
    dark = image.astype(float).mean(axis=2) < 128
    H, W = dark.shape
    segs = []
    for r in range(int(0.8 * H), H):
        for a, b in runs(dark[r]):
            if b - a > 800:
                segs.append((r, a, b))
    segs.sort(key=lambda q: q[1])
    panels = []
    for r, a, b in segs:
        if panels and a < max(q[2] for q in panels[-1]) - 100:  # overlaps the panel's axis
            panels[-1].append((r, a, b))
        else:
            panels.append([(r, a, b)])
    taxes = []
    for p in panels:
        r0 = min(q[0] for q in p)
        a = int(min(q[1] for q in p))
        b = int(max(q[2] for q in p))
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
    bars = []
    for i, ax in enumerate(taxes):
        lo = 0 if i == 0 else taxes[i - 1]["b"] + 10
        hi = ax["b"]
        best = None
        for c in range(lo, hi):
            for a, b in runs(dark[:ax["row"] - 30, c]):
                if b - a >= 150 and (best is None or b - a > best[2] - best[1]):
                    best = (c, a, b)
        if best is None or i >= len(bar_tops) or bar_tops[i] is None:
            bars.append(None)
            continue
        bc, ba, bb = best
        cols = [c for c in range(bc - 30, bc + 30) if dark[ba + 5:bb - 5, c].all()]
        c1 = max(cols)
        tr = [r for r in range(ba - 3, bb + 4) if dark[r, c1 + 1:c1 + 13].all()]
        tg = sorted(float(np.mean(g)) for g in group(tr) if 2 <= len(g) <= 25)
        top = bar_tops[i]
        vals = [top - top * j / (len(tg) - 1) for j in range(len(tg))]
        sg, sb = np.polyfit(tg, vals, 1)
        smis = float(np.max(np.abs(np.polyval([sg, sb], tg) - np.array(vals))) / abs(sg))
        if len(tg) == 2:  # two end caps fit exactly: take half a cap's thickness instead
            smis = 3.0
        bars.append({"col": (min(cols), c1), "rows": (int(ba), int(bb)), "per_px": float(-sg), "smis": smis,
                     "nticks": len(tg), "top": top})
    return {"dark": dark, "taxes": taxes, "bars": bars}


def col_of(ax, t):
    return (t - ax["bt"]) / ax["at"]


def zeros(cal, panel):
    ax = cal["taxes"][panel]
    c = int(round(col_of(ax, -0.1)))
    out = []
    for a, b in runs(cal["dark"][:ax["row"] - 40, c]):
        if b - a > 30:
            continue
        m = 0.5 * (a + b)
        if any(bar and bar["col"][0] - 40 <= c <= bar["col"][1] + 40 and bar["rows"][0] - 15 <= m <= bar["rows"][1] + 15
               for bar in cal["bars"]):
            continue
        out.append(m)
    return out


def trace(image, panel, index, at, bar_tops, bar_panel=None):
    cal = calibrate(image, bar_tops)
    ax = cal["taxes"][panel]
    bar = cal["bars"][panel if bar_panel is None else bar_panel]
    z = zeros(cal, panel)[index]
    dark = cal["dark"]
    c0 = int(round(col_of(ax, 0.05)))
    lab, _ = ndi.label(ndi.binary_dilation(dark, iterations=2))  # bridges thin spots of the scan
    cs = int(round(col_of(ax, -0.1)))
    sl = lab[int(round(z)), cs]
    near = []
    if sl:
        # a trace that falls steeply at t = 0 is a long vertical run there: scan right (to 0.5 ms)
        # for the first column where the stub's own component is a short run
        for cc in range(c0, int(round(col_of(ax, 0.5)))):
            near = [q for q in runs(dark[:, cc]) if lab[q[0], cc] == sl and q[1] - q[0] <= 60]
            if near:
                c0 = cc
                break
    target = z
    if not near and sl:
        # the stub is detached from its trace: the trace starts at the tip of the stub's vertical
        # leg (the end of the stub component farthest from the zero row, between the stub and t = 0.05)
        c0 = int(round(col_of(ax, 0.05)))
        rr, _ = np.nonzero(lab[:, cs:c0 + 10] == sl)
        target = float(rr.max()) if rr.max() - z >= z - rr.min() else float(rr.min())
        near = [q for q in runs(dark[:, c0]) if abs(0.5 * (q[0] + q[1]) - target) < 60 and q[1] - q[0] <= 80]
    if not near:
        near = [q for q in runs(dark[:, c0]) if abs(0.5 * (q[0] + q[1]) - z) < 40]
    r0 = 0.5 * sum(min(near, key=lambda q: abs(0.5 * (q[0] + q[1]) - target)))
    pts = follow(dark, c0, r0, min(dark.shape[1] - 1, ax["b"] + 60))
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
        v = (z - r) * bar["per_px"]
        dpx = 4.0 + bar["smis"] * abs(v) / bar["top"]
        dv = dpx * bar["per_px"]
        out.append({"x": t, "y": float(v), "lo": float(v - dv), "hi": float(v + dv), "px": [float(c), r],
                    "px_lo": r + dpx, "px_hi": r - dpx,
                    "note": "trace %d from the top, zero at its stub (row %.0f); %.5f mA/cm2 per px (%d bar marks, misfit %.1f px); time misfit %.1f px"
                            % (index + 1, z, bar["per_px"], bar["nticks"], bar["smis"], ax["mis"])})
    return out
