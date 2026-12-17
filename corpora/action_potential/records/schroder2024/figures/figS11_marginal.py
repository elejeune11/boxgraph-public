"""Fig. S11 a1 / b1: one 1-D marginal of the HH parameter posterior (blue curve on the diagonal), cropped
with its axis bar. The axis is normalized: the bar's two end ticks are the printed 0 and 1. The reading is
the posterior mode: the column where the blue curve is highest (middle of the columns within 1 px of the
top), at x = the parameter's index given in `at` (1..9: Il:gl, Il:El, K:gk, K:Vt, Km:gm, Km:tau, Na:gNa,
Ca:gCa, noise:theta1). The interval is +-(3 px + the plateau's half width + the calibration misfit); the
columns where the curve is above half its height are given in the note (the posterior's half-max range).
The red ground-truth line of a1, if present, is not blue and is ignored."""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sbmi_lib as L  # noqa: E402

BLUE = (31, 119, 180)


def axis_bar(image):
    """The axis bar: the longest dark horizontal run in the lower part; its end ticks rise from its ends."""
    d = L.dark_mask(image)
    h = d.shape[0]
    best = (0, 0, 0, 0)
    for r in range(h // 2, h):
        for a, b in L.runs(d[r]):
            if b - a > best[0]:
                best = (b - a, r, a, b)
    _, r, a, b = best
    rows = [rr for rr in range(max(0, r - 30), min(h, r + 30)) if any(bb - aa > 0.8 * best[0] for aa, bb in L.runs(d[rr]))]
    top, bot = min(rows), max(rows)
    # end ticks: dark columns leaving the bar (down, as drawn here, or up) at either end
    cols = [c for c in range(a, b + 1)
            if (bot + 20 < h and d[bot + 2:bot + 20, c].all()) or d[max(0, top - 20):top - 2, c].all()]
    left = [c for c in cols if c < a + 0.2 * (b - a)]
    right = [c for c in cols if c > b - 0.2 * (b - a)]
    if not left or not right:
        raise ValueError("end ticks of the axis bar not found")
    return top, 0.5 * (min(left) + max(left)), 0.5 * (min(right) + max(right))


def read(image, at):
    top, c0, c1 = axis_bar(image)
    cal = L.Cal([c0, c1], [0.0, 1.0])
    m = L.color_mask(image, BLUE, 60)
    m[top - 2:, :] = False
    cols = np.arange(m.shape[1])
    hgt = np.zeros(len(cols))
    for c in cols:
        rr = np.flatnonzero(m[:, c])
        if rr.size:
            hgt[c] = top - rr.min()
    # keep the curve over the axis bar only (2-D panels lie to the right)
    hgt[: int(c0) - 5] = 0
    hgt[int(c1) + 6:] = 0
    hmax = hgt.max()
    if hmax <= 0:
        return [{"x": float(at[0]), "y": None, "note": "no blue curve above the axis bar"}]
    peak = np.flatnonzero(hgt >= hmax - 1)
    cp = 0.5 * (peak.min() + peak.max())
    halfw = 0.5 * (peak.max() - peak.min())
    above = np.flatnonzero(hgt >= 0.5 * hmax)
    unit = cal.per_px()
    y = cal.val(cp)
    half = (3 + halfw) * unit
    # a red ground-truth line drawn over the curve next to its top may hide the true top: widen over it
    red = L.color_mask(image, (214, 39, 40), 60)
    red[top - 2:, :] = False
    rc = np.flatnonzero(red.sum(axis=0) > 40)
    hidden = ""
    if rc.size and (abs(rc.min() - peak.max()) <= 15 or abs(rc.max() - peak.min()) <= 15):
        half = max(half, (max(abs(rc.min() - cp), abs(rc.max() - cp)) + 3) * unit)
        hidden = "; the red ground-truth line covers the curve beside its top: interval widened over the line"
    note = (f"posterior mode at column {cp:.0f} (bar ends {c0:.0f}, {c1:.0f}); half-max range "
            f"{cal.val(above.min()):.3f} to {cal.val(above.max()):.3f} (normalized){hidden}")
    return [L.point(at[0], y, half, cp, top - hmax, note)]
