# Eq. S13: mu = <r^2>/(4 t), with <r^2> the cohort's mean MSD at t (linear interpolation between
# the plotted times). The paper averages the per-cell mu; with every cell's MSD taken at the same t,
# that average is the mean MSD at t over 4t. Output: one value per cohort, x = 1 KO, 2 WT,
# 3 KO+CD44, 4 WT+CD44.


def _at(curve, t):
    pts = sorted(zip(curve["x"], curve["y"]))
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        if x0 <= t <= x1:
            return y0 + (y1 - y0) * (t - x0) / (x1 - x0) if x1 > x0 else y0
    if pts and abs(pts[-1][0] - t) < 1e-9:
        return pts[-1][1]
    raise ValueError(f"t = {t} outside the curve's x range")


def run(inputs, settings):
    t = inputs["t"]
    ys = [_at(inputs[k], t) / (4.0 * t) for k in ("msd_ko", "msd_wt", "msd_kocd44", "msd_wtcd44")]
    return {"mu": {"x": [1.0, 2.0, 3.0, 4.0], "y": ys}}
