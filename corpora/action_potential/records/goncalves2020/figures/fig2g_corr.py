"""Fig. 2g (page 6): average correlation between ground-truth and posterior-sample receptive fields, bar by
bar: 1 Prior, 2 SMC-ABC, 3 SNPE, 4 MCMC (the order of the tick labels), with their grey SD error bars.

Calibration (see _ax.py): y from the three tick marks left of the y spine matched to 0.0, 0.5, 1.0;
the categories are the four tick marks below the x spine, numbered 1-4 from the left.
Reading, at each category tick column c:
- the bar: in the column c + 0.12 * (tick spacing) (clear of the error bar), the top of the topmost
  non-paper run above the x spine; for a run under 30 px tall (the Prior's zero-height hairline and the
  thin SMC-ABC bar) the value is the run's centre and the interval spans the whole run; otherwise the
  value is the top edge, moved down by half the outline stroke where the bar's ink reaches below the
  zero row (the rounded SMC-ABC bar), +-(that half stroke + 3 px);
- the error bar: the grey (about RGB 100,100,100) pixels within 4 px of c; its top and bottom rows are
  the SD ends, widened by 3 px for their anti-aliased caps.
Every interval adds the calibration misfit.
"""
import importlib.util
from pathlib import Path

import numpy as np

_spec = importlib.util.spec_from_file_location("_ax", Path(__file__).with_name("_ax.py"))
A = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(A)


def read(image, at):
    d = A.dark(image, 40)
    H, W = d.shape
    yc0, yc1, yr0, yr1 = A.y_spine(d, 0, W // 3)
    xr0, xr1, xc0, xc1 = A.x_spine(d, H // 2, H)
    yt = sorted(A.y_ticks(d, yc0, yr0, yr1))
    fy, iy, my = A.fit(yt, [1.0, 0.5, 0.0])
    per = abs(float(fy(0.0)) - float(fy(1.0)))
    xt = sorted(c for c, n in A.x_ticks(d, xr1, xc0, xc1))
    sp = float(np.median(np.diff(xt)))
    rgb = image[..., :3].astype(int)
    ink = rgb.min(axis=2) < 235
    grey = A.colour(image, (100, 100, 100), 35) & ((rgb.max(axis=2) - rgb.min(axis=2)) < 20)
    out = []
    for k, c in enumerate(xt, start=1):
        cb = int(round(c + 0.12 * sp))
        rr = [r for r in A.runs(ink[: xr0 - 5, cb]) if r[0] > 5]
        a, b = rr[0]
        if b - a + 1 < 30:
            row = (a + b) / 2.0
            y = float(fy(row))
            lo, hi = float(fy(b + 3 + my)), float(fy(a - 3 - my))
            note = f"thin bar or hairline {b - a + 1} px tall: centre, interval spans the run"
        else:
            # a bar drawn with an outline stroke reaches below the zero row by half the stroke width;
            # its value is then the top edge moved down by that half width
            s = max(0.0, b - float(iy(0.0)))
            row = a + s
            y = float(fy(row))
            lo, hi = y - (s + 3 + my) * per, y + (s + 3 + my) * per
            note = f"bar top edge, moved {s:.0f} px for half the outline stroke"
        g = grey[:, int(c) - 4:int(c) + 5].any(axis=1)
        g[xr0 - 5:] = False
        gr = np.nonzero(g)[0]
        rec = {"x": float(k), "y": y, "lo": lo, "hi": hi, "px": [cb, row],
               "note": note + f"; y misfit {my:.2f} px"}
        if len(gr):
            top, bot = int(gr.min()), int(gr.max())
            rec.update({"bar_hi": float(fy(top)), "bar_lo": float(fy(bot)),
                        "bar_hi_outer": float(fy(top - 3 - my)), "bar_lo_outer": float(fy(bot + 3 + my)),
                        "px_lo": top, "px_hi": bot})
        out.append(rec)
    return out
