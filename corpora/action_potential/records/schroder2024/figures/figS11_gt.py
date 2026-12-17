"""Fig. S11 a1: the red vertical ground-truth line drawn over one 1-D marginal of the HH parameter posterior,
on the panel's normalized axis (the axis bar's end ticks are the printed 0 and 1); x = the parameter's index
given in `at` (1..9 as in figS11_marginal; a1 has no Ca:gCa panel). The value is the line's middle column,
+-(half its width + 1 px + the calibration misfit)."""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import figS11_marginal as M  # noqa: E402
import sbmi_lib as L  # noqa: E402

RED = (214, 39, 40)


def read(image, at):
    top, c0, c1 = M.axis_bar(image)
    cal = L.Cal([c0, c1], [0.0, 1.0])
    m = L.color_mask(image, RED, 60)
    m[top - 2:, :] = False
    tall = np.array([max([b - a + 1 for a, b in L.runs(m[:, c])] or [0]) for c in range(m.shape[1])])
    if tall.max() < 40:
        return [{"x": float(at[0]), "y": None, "note": "no red ground-truth line"}]
    cols = np.flatnonzero(tall >= 0.8 * tall.max())
    cc = 0.5 * (cols.min() + cols.max())
    half = (0.5 * (cols.max() - cols.min() + 1) + 1) * cal.per_px()
    rows = np.flatnonzero(m[:, int(cc)])
    return [L.point(at[0], cal.val(cc), half, cc, float(rows.mean()),
                    f"red line columns {cols.min()}-{cols.max()} (bar ends {c0:.0f}, {c1:.0f})")]
