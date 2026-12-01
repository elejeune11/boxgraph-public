"""Error bars of Fig. 2E-F (PDF p. 7), added to the markers read by _cms_points.py.

The markers (centre, value, interval) come unchanged from _cms_points.read_markers, which is pinned
by its hash. The row-to-value line is recovered exactly from those markers (each value is a linear
function of its row), and the calibration misfit from their intervals.
Bars: from the marker centre, the column (+-3 px) is walked up and down through dark pixels
(max channel < 100, grey-free). Each row is classed by the width of the dark run that contains the
column: wider than 0.5 marker widths is marker or cap, narrower is stem. An end is read only when
the walk leaves the marker, follows a stem for at least 2 rows and ends in a cap (a run at least
0.6 marker widths wide and reaching 0.25 marker widths on both sides of the column); the end is
the middle row of the cap, +-(half the cap thickness + 2 px) plus misfit for the outer bound.
Otherwise the bar is hidden inside the marker (or the joining line or the x axis is met first):
the end is then reported as the marker edge, i.e. the bar is at most the marker, and the note says so.
"""
import hashlib
import importlib.util
from pathlib import Path

import numpy as np

SHARED = Path(__file__).with_name("_cms_points.py")
SHARED_SHA256 = "afd805deb507f02369340ef80a87bb2aedc99f60a60095f8efac1df3d600e04d"


def _run(row, c):
    """Left and right ends of the dark run containing column c (or a dark pixel within 3 px)."""
    W = row.size
    hits = [c + d for d in (0, -1, 1, -2, 2, -3, 3) if 0 <= c + d < W and row[c + d]]
    if not hits:
        return None
    a = b = hits[0]
    while a > 0 and row[a - 1]:
        a -= 1
    while b < W - 1 and row[b + 1]:
        b += 1
    return a, b


def _walk(dark, c, r, step, mp):
    H = dark.shape[0]
    rows = []
    i = r
    while 0 <= i < H:
        run = _run(dark[i], c)
        if run is None:
            break
        rows.append((i, run))
        i += step
    # classify
    k = 0
    while k < len(rows) and rows[k][1][1] - rows[k][1][0] + 1 > 0.5 * mp:
        k += 1
    edge = rows[k - 1][0] if k else r
    s = k
    while s < len(rows) and rows[s][1][1] - rows[s][1][0] + 1 <= 0.5 * mp:
        s += 1
    stem = s - k
    cap = []
    while s < len(rows):
        a, b = rows[s][1]
        if b - a + 1 >= 0.6 * mp and c - a >= 0.25 * mp and b - c >= 0.25 * mp:
            cap.append(rows[s][0])
            s += 1
        else:
            break
    if stem >= 2 and cap and s == len(rows):
        return edge, cap
    return edge, None


def read_bars(img, spec):
    if hashlib.sha256(SHARED.read_bytes()).hexdigest() != SHARED_SHA256:
        raise RuntimeError("_cms_points.py changed: re-check this reading and update SHARED_SHA256")
    sp = importlib.util.spec_from_file_location("_cms_points", SHARED)
    mod = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(mod)
    pts = mod.read_markers(img, **spec)
    rows = np.array([p["px"][1] for p in pts])
    ys = np.array([p["y"] for p in pts])
    fy = np.polyfit(rows, ys, 1)
    ry = max(0.0, float(np.mean([p["hi"] - p["y"] for p in pts])) - 3 * abs(fy[0]))
    f = img.astype(float)
    mx, mn = f.max(2), f.min(2)
    dark = (mx < 100) & (mx - mn < 40)
    mp = spec["marker_px"]
    out = []
    for p in pts:
        c, r = int(round(p["px"][0])), int(round(p["px"][1]))
        rec = dict(p)
        notes = [p["note"]]
        ends = {}
        for name, step in (("hi", -1), ("lo", 1)):
            edge, cap = _walk(dark, c, r, step, mp)
            if cap:
                mid = 0.5 * (cap[0] + cap[-1])
                pad = (0.5 * len(cap) + 2) * abs(fy[0]) + ry
                v = float(np.polyval(fy, mid))
                ends[name] = (v, v + pad if name == "hi" else v - pad, mid)
                notes.append(f"{name} bar end: cap at row {mid:.0f}")
            else:
                v = float(np.polyval(fy, edge))
                pad = 2 * abs(fy[0]) + ry
                ends[name] = (v, v + pad if name == "hi" else v - pad, float(edge))
                notes.append(f"{name} bar end hidden in the marker: at most the marker edge (row {edge})")
        rec.update({"bar_hi": ends["hi"][0], "bar_hi_outer": ends["hi"][1], "px_lo": ends["hi"][2],
                    "bar_lo": ends["lo"][0], "bar_lo_outer": ends["lo"][1], "px_hi": ends["lo"][2],
                    "note": "; ".join(notes)})
        out.append(rec)
    return out
