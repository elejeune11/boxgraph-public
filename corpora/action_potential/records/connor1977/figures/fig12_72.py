# Fig. 12 (p. 96): voltage trajectories for constant currents of 7.00, 7.11 and 7.2 uA/cm2 applied to the
# leakage, capacitive and I_A branches. CURVE selects the trajectory: "low" = 7.00 (lowest line once the
# three separate; earlier the three lines overlap and the lowest edge of the bundle is read), "mid" = 7.11,
# "top" = 7.2.
# Calibration from the image, allowing for the slight skew of the scan: the axes are located column by
# column / row by row; tick marks on the time axis are every 25 ms from t = 0 at the Vm axis (labels 100,
# 200, ..., 500 at every fourth), tick marks on the Vm axis every 1.5 mV from -70 at the time axis (labels
# -64, -58, -52 at every fourth). An affine map (t, Vm) -> (column, row) is fitted to all ticks.
import numpy as np

CURVE = "top"


def _runs(m):
    m = np.concatenate([[False], m, [False]])
    d = np.diff(m.astype(int))
    return list(zip(np.where(d == 1)[0], np.where(d == -1)[0] - 1))


def _longest(m):
    r = _runs(m)
    if not r:
        return 0, (0, 0)
    a, b = max(r, key=lambda t: t[1] - t[0])
    return b - a + 1, (a, b)


def read(image, at):
    img = np.asarray(image)
    gray = img[..., :3].mean(axis=2) if img.ndim == 3 else img.astype(float)
    dark = gray < 128
    H, W = dark.shape
    # time axis: in each column of the lower half, the lowest long horizontal dark line
    r0 = max(range(H // 2, H), key=lambda r: _longest(dark[r, :])[0])
    _, (xl, xr) = _longest(dark[r0, :])
    axis_row = {}
    for c in range(xl + 30, xr - 30):
        col = dark[r0 - 25:r0 + 26, c]
        rows = np.where(col)[0]
        if len(rows):
            # the axis line is the lowest dark run in this window
            runs = _runs(col)
            p, q = runs[-1]
            axis_row[c] = r0 - 25 + 0.5 * (p + q)
    cs = np.array(sorted(axis_row))
    rs = np.array([axis_row[c] for c in cs])
    ax_fit = np.polyfit(cs, rs, 1)  # time-axis line: row = f(col)
    # Vm axis: the longest vertical dark line in the left fifth; follow it row by row
    c0 = max(range(W // 5), key=lambda c: _longest(dark[:, c])[0])
    _, (yt, yb) = _longest(dark[:, c0])
    yax = {}
    for r in range(yt + 20, int(np.polyval(ax_fit, c0)) - 40):
        row = dark[r, max(c0 - 25, 0):c0 + 26]
        runs = _runs(row)
        if runs:
            p, q = runs[0]
            yax[r] = max(c0 - 25, 0) + 0.5 * (p + q)
    yrs = np.array(sorted(yax))
    ycs = np.array([yax[r] for r in yrs])
    y_fit = np.polyfit(yrs, ycs, 1)  # Vm-axis line: col = g(row)
    pts, vals = [], []
    # time ticks: dark 10..20 px above the time-axis line, narrow
    above = np.array([all(dark[int(round(np.polyval(ax_fit, c))) - k, c] for k in range(12, 20))
                      for c in range(W)])
    tc = [0.5 * (p + q) for p, q in _runs(above) if q - p < 20]
    origin_c = np.polyval(y_fit, np.polyval(ax_fit, np.polyval(y_fit, r0)))  # where the axes meet
    tc = [c for c in tc if c > origin_c + 30]
    s = np.median(np.diff(tc)) if len(tc) > 2 else 95.0
    for c in tc:
        k = (c - origin_c) / s
        if abs(k - round(k)) < 0.25:
            pts.append((c, np.polyval(ax_fit, c)))
            vals.append((25.0 * round(k), -70.0))
    # Vm ticks: dark 10..20 px right of the Vm-axis line
    right = np.array([all(dark[r, min(int(round(np.polyval(y_fit, r))) + k, W - 1)] for k in range(12, 20))
                      if yt <= r < H else False for r in range(H)])
    vr = [0.5 * (p + q) for p, q in _runs(right) if q - p < 20]
    origin_r = np.polyval(ax_fit, origin_c)
    vr = [r for r in vr if r < origin_r - 30]
    # The Vm ticks are not evenly spaced between labels (4 intervals from -70 to -64, 3 from -64 to -58,
    # 4 from -58 to -52), so Vm is calibrated piecewise-linearly through the LABELLED ticks: those with
    # printed text to their left. From the bottom they are -64, -58, -52; -70 is on the time axis.
    # labels: rows with printed text in a strip left of the Vm axis, grouped into blobs; the centre of a
    # label marks its tick (the trajectories can hide tick marks next to the axis)
    textrow = np.array([dark[r, max(int(round(np.polyval(y_fit, r))) - 140, 0):
                             max(int(round(np.polyval(y_fit, r))) - 25, 1)].sum() > 2 if yt <= r < H else False
                        for r in range(H)])
    blobs = [0.5 * (p + q) for p, q in _runs(textrow) if 15 <= q - p <= 80]
    labelled = sorted([b for b in blobs if b < origin_r - 60], reverse=True)[:3]
    v_rows = [origin_r] + labelled          # rows at the Vm axis, from the bottom
    v_vals = [-70.0, -64.0, -58.0, -52.0][:len(v_rows)]
    # time: ticks every 25 ms from t = 0 at the Vm axis (uniform; labels 100 ... 500 at every fourth)
    pts = np.array(pts)
    tv = np.array([v[0] for v in vals])
    A = np.column_stack([np.ones(len(tv)), tv])
    cc, *_ = np.linalg.lstsq(A, pts[:, 0], rcond=None)
    rms = float(np.sqrt(np.mean((A @ cc - pts[:, 0]) ** 2)))
    axis_slope = ax_fit[0]

    def col_of_t(t):
        return cc[0] + cc[1] * t

    def v_of_row(c, r):
        # remove the skew of the time axis, then interpolate between labelled ticks
        r0_ = r - axis_slope * (c - origin_c)
        return float(np.interp(-r0_, [-x for x in v_rows], v_vals, left=np.nan, right=np.nan))

    res = []
    top_limit = labelled[-1] + 0.6 * (labelled[-2] - labelled[-1]) if len(labelled) >= 2 else 0
    top_limit = v_rows[-1] + (v_rows[-2] - v_rows[-1]) * (1 - (-55.5 - v_vals[-1]) / (v_vals[-2] - v_vals[-1]))
    for t in at:
        c = int(round(col_of_t(t)))
        col = dark[:, c - 1:c + 2].any(axis=1)
        axis_r = np.polyval(ax_fit, c)
        # after the first few ms the trajectories lie above -64 mV; below it is the 't(ms)' label
        bottom = v_rows[1] if len(v_rows) > 1 else axis_r - 30
        runs = [(p, q) for p, q in _runs(col) if p > top_limit and q < bottom and q - p < 80]
        if not runs:
            res.append({"x": t, "y": None, "note": "no trajectory found at this time"})
            continue
        if CURVE == "low":
            p, q = runs[-1]
            r = q - 6.0 if q - p > 18 else 0.5 * (p + q)  # bundle: the lowest line's centre
        elif CURVE == "top":
            p, q = runs[0]
            r = p + 6.0 if q - p > 18 else 0.5 * (p + q)
        else:
            # 7.11 is the line just above the lowest (7.00) once they separate; 7.2 is above it or has ended
            if len(runs) < 2:
                res.append({"x": t, "y": None, "note": "the 7.11 trajectory is not separate from the others here"})
                continue
            p, q = runs[-2]
            r = 0.5 * (p + q)
        v = v_of_row(c, r)
        # 95% interval: half the line width (6 px) and 3 px for placing a label's tick, doubled; in mV at
        # the local scale of the piecewise calibration
        e_px = 2 * np.sqrt(6.0 ** 2 + 3.0 ** 2)
        lo, hi = v_of_row(c, r + e_px), v_of_row(c, r - e_px)
        res.append({"x": t, "y": v, "lo": lo, "hi": hi, "px": [float(c), float(r)],
                    "px_lo": float(r + e_px), "px_hi": float(r - e_px),
                    "note": f"time: {len(tv)} ticks, rms {rms:.1f} px; Vm: piecewise through labelled ticks at rows "
                            + ", ".join(f"{x:.0f}" for x in v_rows)})
    return res
