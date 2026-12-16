"""Temporal filters of the LN model (Appendix 1-figure 1a, page 34; Appendix 1-figure 3a-d, page 35):
the value of each filter parameter f0..f8 for one line: the ground truth (green line with dots) or the
SNPE posterior mean (blue line with dots).

Calibration (see _ax.py): y from the six tick marks left of the y spine matched top to bottom to 3, 2,
1, 0, -1, -2; x from the three tick marks below the x spine matched to the labels f0, f4, f8, read as
the parameter indices 0, 4, 8.
Reading, at each index k (the column of x = k): the runs of the line's colour in that column, leaving
out a run with black legend text within 400 px to its right on the same rows (the legend's sample);
the longest run is the dot (its diameter exceeds the line's width) and its centre is the value,
+-(a quarter of the run + 2 px + the misfit). A dot partly covered by another line's dot (a run under
90% of the full dot (the longest dot run of this colour in the panel)) has one free edge, the end not touching other ink; its centre is placed half a
full dot from that edge, and its interval widened by 3 px. Where the dot is hidden under the other
line's dot (a run under 25% of the full dot (the longest dot run of this colour in the panel), or none), the other colour's dot is read and the note
says so; its interval is then half the covering dot + the misfit (the hidden dot may sit anywhere
under it).
"""
import importlib.util
from pathlib import Path

import numpy as np

_spec = importlib.util.spec_from_file_location("_ax", Path(__file__).with_name("_ax.py"))
A = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(A)

COL = {"green": (48, 192, 88), "blue": (40, 120, 232)}  # Appendix 1-figure 1a
COL3 = {"green": (68, 180, 92), "blue": (68, 124, 188)}  # Appendix 1-figure 3 (other palette)


def read_filter(image, at, which, colours=None):
    colours = COL if colours is None else colours
    d = A.dark(image, 40)
    H, W = d.shape
    yc0, yc1, yr0, yr1 = A.y_spine(d, 0, W // 3)
    xr0, xr1, xc0, xc1 = A.x_spine(d, H // 2, H)
    yt = sorted(A.y_ticks(d, yc0, yr0, yr1))
    fy, iy, my = A.fit(yt, [3, 2, 1, 0, -1, -2])
    xt = sorted(c for c, n in A.x_ticks(d, xr1, xc0, xc1))
    fx, ix, mx = A.fit(xt, [0, 4, 8])
    per = abs(float(fy(0.0)) - float(fy(1.0)))
    other = "blue" if which == "green" else "green"
    masks = {}
    for k, rgb in colours.items():
        m = A.colour(image, rgb, 45)
        m[:, : yc1 + 5] = False
        m[xr0 - 5:, :] = False
        masks[k] = m

    def dot_runs(m, c):
        return [(a, b) for a, b in A.runs(m[:, c - 1:c + 2].any(axis=1))
                if b - a >= 3 and not d[max(a - 20, 0):b + 20, c + 30:c + 400].any()]

    cols = [int(round(float(ix(k)))) for k in range(9)]
    lens = [max((b - a + 1 for a, b in dot_runs(masks[which], c)), default=0) for c in cols]
    dot = float(max(lens))
    out = []
    for xs in at:
        x = float(xs)
        c = int(round(float(ix(x))))
        rr = dot_runs(masks[which], c)
        note = ""
        extra = 0.0
        if not rr or max(b - a + 1 for a, b in rr) < 0.25 * dot:
            rr = dot_runs(masks[other], c)
            note = f"this line's dot is under the {other} dot here: that dot read; "
        if not rr:
            out.append({"x": x, "y": None, "note": "no dot found in this column"})
            continue
        a, b = max(rr, key=lambda t: t[1] - t[0])
        row = (a + b) / 2.0
        if b - a + 1 < 0.9 * dot and not note:
            # partly covered: the end not touching other ink is the dot's own edge
            ink = image[..., :3].astype(int).min(axis=2) < 200
            below = ink[min(b + 3, H - 1), c] and not masks[which][min(b + 3, H - 1), c]
            row = a + dot / 2.0 if below else b - dot / 2.0
            extra = 3.0
            note = f"dot partly covered ({b - a + 1} of {dot:.0f} px): centre placed half a dot from its free edge; "
        y = float(fy(row))
        dy = ((b - a + 1) / 4.0 + 2 + my + extra) * per
        if note.startswith("this line's dot is under"):
            # the hidden dot's centre may lie anywhere that keeps it covered
            dy = ((b - a + 1) / 2.0 + my) * per
        out.append({"x": x, "y": y, "lo": y - dy, "hi": y + dy, "px": [c, row],
                    "note": note + f"dot run {b - a + 1} px; y misfit {my:.2f} px, x misfit {mx:.2f} px"})
    return out
