"""Reader for SI Fig. S14 (PDF p. 20): repeated stress relaxation, one panel per gel, six cycles
drawn as dense marker curves in six colours, normalized stress against log time.

From the image only:
- y calibration: _box.py's `panels` and `calibrate` (tick marks matched to the printed labels
  0.0 ... 1.0; misfit reported);
- x calibration (log10): the tick marks under the x axis; the longest ones (at least 70% of the
  longest run) are the labelled decades, matched in order to 0.1, 1, 10, 100 and fitted with a
  line in log10 (misfit reported);
- the curve of a cycle: in the 7 columns around the requested time, the pixels nearest (RGB
  distance under 60) to that cycle's colour, sampled from the curves on the page (cycle 1 dark
  grey, 2 red, 3 blue, 4 green, 5 purple, 6 gold, as in the legend of the right panel).  The
  marker band's middle is the value; its top and bottom (widened by the misfit) the interval.
  Where a later cycle is drawn over an earlier one, only the visible part is read, and the
  interval says so by its width."""
import importlib.util
from pathlib import Path

import numpy as np

COLOURS = {1: (80, 80, 80), 2: (240, 65, 72), 3: (35, 115, 215), 4: (55, 172, 111),
           5: (175, 118, 228), 6: (200, 152, 8)}
LABELS = [0.0, 0.2, 0.4, 0.6, 0.8, 1.0]
DECADES = [0.1, 1.0, 10.0, 100.0]


def _box():
    spec = importlib.util.spec_from_file_location("grolman2020_box", Path(__file__).with_name("_box.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def calibrate(im):
    B = _box()
    ax = B.panels(im)[0]
    cal = B.calibrate(im, ax, im.shape[1], LABELS)
    d = B._dark(im)
    H, W = d.shape
    xr = int(cal["x_row"])
    rows = [r for r in range(max(0, xr - 15), min(H, xr + 15)) if d[r, ax[1] + 5:ax[1] + 400].mean() > 0.6]
    xb = max(rows)
    lx = {c: B._run_from(d[xb + 1:, c]) for c in range(ax[1] + 3, W)}
    ticks = [((g[0] + g[-1]) / 2 + 0.5, max(lx[c] for c in g))
             for g in B._groups([c for c, n in lx.items() if 4 <= n <= 80]) if len(g) <= 14]
    longest = max(n for _, n in ticks)
    major = [p for p, n in ticks if n >= 0.7 * longest]
    if len(major) != len(DECADES):
        raise ValueError(f"found {len(major)} decade ticks {major}, expected {len(DECADES)}")
    v = np.log10(DECADES)
    bx, ax0 = np.polyfit(np.array(major), v, 1)
    xmis = float(np.max(np.abs(np.array(major) - (v - ax0) / bx)))
    cal.update(bx=bx, ax0=ax0, xmisfit=max(xmis, 0.5), plot_left=ax[1] + 5, plot_bottom=xr - 3)
    return B, cal


def read_cycle(im, cycle, at):
    B, cal = calibrate(im)
    f = im.astype(float)
    ref = np.array(COLOURS[cycle], float)
    near = np.sqrt(((f - ref) ** 2).sum(axis=2)) < 60
    near[cal["plot_bottom"]:, :] = False
    near[:, :cal["plot_left"]] = False
    top_row = int(round((LABELS[-1] + 0.1 - cal["a"]) / cal["b"]))     # 1.1, above the top label
    near[:max(0, top_row), :] = False
    out = []
    for t in at:
        c = int(round((np.log10(t) - cal["ax0"]) / cal["bx"]))
        rows = np.nonzero(near[:, c - 3:c + 4].any(axis=1))[0]
        if len(rows) == 0:
            out.append({"x": t, "y": None, "note": f"cycle {cycle}: no pixels of its colour at column {c}"})
            continue
        g = max(B._groups(rows.tolist(), gap=3), key=len)
        r0, r1 = g[0], g[-1]
        mid = 0.5 * (r0 + r1)
        y = B.to_value(cal, mid)
        lo, hi = B.to_value(cal, r1 + cal["misfit"]), B.to_value(cal, r0 - cal["misfit"])
        out.append({"x": t, "y": float(y), "lo": float(min(lo, hi)), "hi": float(max(lo, hi)),
                    "px": [c, mid], "px_lo": r0, "px_hi": r1,
                    "note": f"cycle {cycle}; {cal['ticks']} y ticks (misfit {cal['misfit']:.1f} px), "
                            f"4 decade ticks (misfit {cal['xmisfit']:.1f} px); marker band rows {r0}-{r1} at column {c}"})
    return out
