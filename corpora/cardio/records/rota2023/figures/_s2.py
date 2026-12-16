"""Shared code for the left column of Fig. S2 (PDF p. 14): the distribution (probability per bin) of
the sampled radius, one blue MATLAB line per panel, plotted with its box drawn.

Calibration: see _rota.calibrate_box (frame lines and inward ticks; every limit is a printed label).
Curve: the blue mask (blue well above red); at each requested x, the columns within +/- 2 px of its
pixel position, and in them the blue pixels' row range: the value is its centre, the interval
half its extent (the line's thickness and the histogram's steps) + 2 px + the calibration misfit.
"""
import importlib.util
from pathlib import Path

import numpy as np

_spec = importlib.util.spec_from_file_location("rota_fig", Path(__file__).with_name("_rota.py"))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)


def read_curve(image, at, cal, mask=None):
    """mask: the line's colour mask (default: MATLAB blue)."""
    x, y = cal["x"], cal["y"]
    m = F.inside(F.blue(image) if mask is None else mask, cal["box"], inset=2)
    mis = max(x.mis, y.mis)
    out = []
    for v in at:
        c = x.pixel(float(v))
        cols = m[:, int(round(c)) - 2:int(round(c)) + 3]
        rows = np.flatnonzero(cols.any(axis=1))
        if len(rows) == 0:
            out.append({"x": float(v), "y": None, "note": "no blue pixels at this x"})
            continue
        # the line's own run: the longest group of consecutive rows (bridging 3 px)
        groups = []
        for r in rows:
            if groups and r - groups[-1][-1] <= 3:
                groups[-1].append(r)
            else:
                groups.append([r])
        g = max(groups, key=len)
        r0, r1 = g[0], g[-1]
        rc = (r0 + r1) / 2.0
        err = (r1 - r0) / 2.0 + 2.0 + mis
        out.append({"x": float(v), "y": y.value(rc), "lo": y.value(rc + err), "hi": y.value(rc - err),
                    "px": [c, rc], "px_lo": rc - err, "px_hi": rc + err,
                    "note": f"line rows {r0}-{r1} at column {c:.0f}"})
    return out
