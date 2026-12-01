"""Fig. 2B (PDF p. 3): the strain step of the stress relaxation test (strain against time), a thick
black line.  From the image only: y calibration by _box.py (tick marks matched to the printed
labels 0.0 ... 1.0); x calibration from the tick marks under the x axis, the longer ones matched in
order to the printed labels 0, 500, 1000, 1500, 2000 and fitted with a line (misfit reported).  At
each requested time the line is the band of dark pixels in the 7 columns around it, above the x
axis; its middle is the value and its top and bottom (widened by the misfit) the interval."""
import importlib.util
from pathlib import Path

import numpy as np

LABELS = [0.0, 0.2, 0.4, 0.6, 0.8, 1.0]
XLABELS = [0.0, 500.0, 1000.0, 1500.0, 2000.0]


def read(image, at):
    spec = importlib.util.spec_from_file_location("grolman2020_box", Path(__file__).with_name("_box.py"))
    B = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(B)
    ax = B.panels(image)[0]
    cal = B.calibrate(image, ax, image.shape[1], LABELS)
    d = B._dark(image)
    H, W = d.shape
    xr = int(cal["x_row"])
    rows = [r for r in range(max(0, xr - 15), min(H, xr + 15)) if d[r, ax[1] + 5:ax[1] + 300].mean() > 0.6]
    xb = max(rows)
    lx = {c: B._run_from(d[xb + 1:, c]) for c in range(ax[1] + 3, W)}
    ticks = [((g[0] + g[-1]) / 2 + 0.5, max(lx[c] for c in g))
             for g in B._groups([c for c, n in lx.items() if 4 <= n <= 80]) if len(g) <= 14]
    longest = max(n for _, n in ticks)
    major = [p for p, n in ticks if n >= 0.7 * longest]
    if len(major) != len(XLABELS):
        raise ValueError(f"found {len(major)} major x ticks {major}, expected {len(XLABELS)}")
    bx, a0 = np.polyfit(np.array(major), np.array(XLABELS), 1)
    xmis = float(np.max(np.abs(np.array(major) - (np.array(XLABELS) - a0) / bx)))
    out = []
    for t in at:
        c = int(round((t - a0) / bx))
        col = d[:min(rows) - 3, c - 3:c + 4].any(axis=1)
        r = np.nonzero(col)[0]
        r = r[r > int(round((1.05 - cal["a"]) / cal["b"]))]     # below the top label: the plot
        if len(r) == 0:
            out.append({"x": t, "y": None, "note": f"no dark line at column {c}"})
            continue
        g = max(B._groups(r.tolist(), gap=2), key=len)
        mid = 0.5 * (g[0] + g[-1])
        y = B.to_value(cal, mid)
        lo, hi = B.to_value(cal, g[-1] + cal["misfit"]), B.to_value(cal, g[0] - cal["misfit"])
        out.append({"x": t, "y": float(y), "lo": float(min(lo, hi)), "hi": float(max(lo, hi)),
                    "px": [c, mid], "px_lo": g[0], "px_hi": g[-1],
                    "note": f"{cal['ticks']} y ticks (misfit {cal['misfit']:.1f} px), {len(major)} x ticks "
                            f"(misfit {xmis:.1f} px); line rows {g[0]}-{g[-1]} at column {c}"})
    return out
