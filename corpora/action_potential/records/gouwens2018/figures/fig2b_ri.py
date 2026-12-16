"""Fig. 2b (page 4): histogram of effective Ri over the 170 models, bar by bar (black bars).
Calibration and bar finding as described in _hist.py: y from the centres of the labels 0, 25, 50;
x from the centres of the labels 0, 500, 1000."""
import importlib.util
from pathlib import Path

import numpy as np

_spec = importlib.util.spec_from_file_location("_hist", Path(__file__).with_name("_hist.py"))
H = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(H)


def read(image, at):
    rgb = image[..., :3].astype(int)
    dark = rgb.max(axis=2) < 90
    cs = dark.sum(axis=0)
    yax = int(cs.argmax())
    rs = dark[:, yax + 20:].sum(axis=1)
    axis_rows = [r for r in np.nonzero(rs > 0.8 * rs.max())[0] if abs(r - rs.argmax()) < 20]
    a_top, a_bot = min(axis_rows), max(axis_rows)
    a_mid = (a_top + a_bot) / 2.0
    ylab = H.label_centres(dark[:, yax - 230:yax - 15], 0, 40, 20)
    ylab = sorted(ylab)
    fy_a, mis_a = H.fit(ylab, [50.0, 25.0, 0.0])
    # second calibration: 0 at the centre of the x axis line, 25 and 50 at their labels
    fy_b, mis_b = H.fit(ylab[:2] + [a_mid], [50.0, 25.0, 0.0])
    fy = (fy_a + fy_b) / 2.0
    # the interval covers both calibrations (their difference at the bar top is added below)
    ymis = max(mis_a, mis_b)
    # tick labels: the first block of text rows below the axis (the axis title is the second)
    trows = [t for t in H.runs(dark[a_bot + 20:, yax - 60:].any(axis=1)) if t[1] - t[0] > 20]
    r0, r1 = trows[0][0] + a_bot + 20, trows[0][1] + a_bot + 21
    xlab = H.label_centres(dark[r0:r1, yax - 60:], 1, 20, 60)
    xlab = [c + yax - 60 for c in xlab]
    fx, xmis = H.fit(xlab, [0.0, 500.0, 1000.0])
    # bar heights
    W = dark.shape[1]
    prof = np.zeros(W)
    for c in range(yax + 15, W):
        col = dark[:a_top, c]
        if col[a_top - 3:a_top].all():
            r = H.runs(col)
            prof[c] = a_top - r[-1][0]
    ink = np.nonzero(prof > 0)[0]
    first, last = int(ink.min()), int(ink.max())
    edges = [first - 0.5, last + 0.5] + [j for j in H.jumps(prof) if first < j < last]
    e0, w = H.lattice(edges, first, last)
    nb = int(round((last + 0.5 - e0) / w))
    per_px = abs(fy[0])
    out = []
    for k in range(nb):
        cq = int(round(e0 + (k + 0.25) * w))
        cc = e0 + (k + 0.5) * w
        x = float(np.polyval(fx, cc))
        h = prof[cq]
        if h == 0:
            out.append({"x": x, "y": 0.0, "lo": 0.0, "hi": 0.3, "px": [cq, a_top], "note": "no bar"})
            continue
        top = a_top - h
        y = float(np.polyval(fy, top))
        d = 2 * per_px + ymis + abs(np.polyval(fy_a, top) - np.polyval(fy_b, top)) / 2.0
        out.append({"x": x, "y": y, "lo": y - d, "hi": y + d, "px": [cq, top],
                    "note": f"bin {k + 1}, width {w * abs(fx[0]):.1f} ohm cm; y misfit {ymis:.2f}, x misfit {xmis:.1f}"})
    return out
