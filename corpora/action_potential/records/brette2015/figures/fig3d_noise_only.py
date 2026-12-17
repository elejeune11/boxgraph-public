"""Fig. 3 D right (PDF p. 6): vector strength against input frequency, the grey curve labelled
'Noise injection, n=18' (adapted from ref. 23): a thick grey line with short vertical hatch
marks above and below it, taken as its error band. Calibration in _fig3d.py.

Grey: channels within 30 of each other (unsaturated) and mean between 140 and 225, and not navy.
At each x asked, the grey occupancy of each row is averaged over the columns within 2 blocks
(16 px) of it. The solid line is the run of rows occupied over 80% (the hatch marks are
separated by gaps, so their rows are occupied about half the time); its middle is the value,
read to half its thickness plus a block and the calibration misfit. The hatch extent (rows
occupied over 15%, contiguous with the line) gives the band's ends, read as error bars to a
block plus the misfit.

Read only where the grey curve is clear of the navy line and markers (below 3 Hz and from 5 to
10 Hz). A position where the grey line is touched by navy within its band is not read.
"""
import importlib.util
from pathlib import Path

import numpy as np

_spec = importlib.util.spec_from_file_location("brette_fig3d", Path(__file__).with_name("_fig3d.py"))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)


def _runs(v):
    d = np.diff(np.concatenate([[0], np.asarray(v, int), [0]]))
    return list(zip(np.flatnonzero(d == 1).tolist(), np.flatnonzero(d == -1).tolist()))


def read(image, at):
    cal = F.calibrate(image)
    rgb = cal["rgb"]
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    mean = rgb.mean(axis=2)
    spread = rgb.max(axis=2) - rgb.min(axis=2)
    navy = (b - r > 50) & (b > 80) & (r < 110)
    grey = (spread < 30) & (mean > 140) & (mean < 225) & ~navy
    inside = np.zeros_like(grey)
    inside[cal["top"] + 8:cal["bottom"] - 8, cal["left"] + 8:cal["right"] - 8] = True
    grey &= inside
    BLOCK = F.BLOCK
    out = []
    for x in at:
        c = int(round(F.col_of(cal, float(x))))
        occ = grey[:, c - 16:c + 17].mean(axis=1)
        core = [(s, e) for s, e in _runs(occ > 0.8) if e - s >= 8]
        if not core:
            out.append({"x": float(x), "y": None, "note": "no solid grey line found"})
            continue
        s, e = max(core, key=lambda t: t[1] - t[0])
        band = _runs(occ > 0.15)
        bs, be = next((p, q) for p, q in band if p <= s and q >= e)
        if navy[bs - 8:be + 8, c - 16:c + 17].any():
            out.append({"x": float(x), "y": None, "note": "the grey band touches the navy line or a marker here"})
            continue
        row = (s + e - 1) / 2.0
        half = (e - s) / 2.0 + BLOCK + cal["mis"]
        res = {"x": float(x), "y": F.y_of(cal, row), "lo": F.y_of(cal, row + half), "hi": F.y_of(cal, row - half),
               "px": [float(c), row], "px_lo": row - half, "px_hi": row + half,
               "bar_hi": F.y_of(cal, bs), "bar_lo": F.y_of(cal, be - 1),
               "bar_hi_outer": F.y_of(cal, bs - BLOCK - cal["mis"]),
               "bar_lo_outer": F.y_of(cal, be - 1 + BLOCK + cal["mis"]),
               "note": f"solid grey rows {s}-{e - 1}, hatch band rows {bs}-{be - 1} at column {c}"}
        out.append(res)
    return out
