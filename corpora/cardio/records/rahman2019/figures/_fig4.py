"""Shared reading code for Fig. 4 (PDF p. 7): bar charts of wave energy shares (%).
A: stacked bars, the solid lower part is the accelerating waves (perfusion efficiency), the
   hatched upper part the decelerating waves; three bars per group (Rest, Hyperemia, Exercise),
   normal CFR blue, MVD red.
B: four bars at peak exercise, BEW (solid) then BCW (hatched), normal CFR blue and MVD red.

Calibration, from the image (resolution independent):
- dark ink: channel mean below 110; the y axis is the leftmost column whose longest dark run is
  over 40% of the crop height; the x axis the lowest row with a dark run over 40% of the width;
- y ticks point left from the y axis: runs of dark rows (thinner than 4 lw) in the column one axis
  thickness (lw, of the y axis: the x axis merges with the bar outlines) left of the axis (in panel A the labels touch the ticks, so the ink left of the axis cannot be
  followed to its end); their number must equal the printed labels, matched from the x axis upward, and a
  line is fitted; the largest misfit (px) widens every interval.

Bars: a pixel is of the series' hue when it is the series colour or its lighter hatch tint
(`HUE`). Bar columns are runs of columns where over 15% of the plot height is of the hue; runs
narrower than 2% of the width are lines, not bars. In the middle half of each bar:
- the top of the bar is the highest row where over half the band is of the hue;
- the top of the solid part is the highest row of the run of rows, rising from the x axis, where
  over 85% of the band is the saturated colour (`SOLID`); hatched rows are a pattern of colour and
  white and fall below that.
The bars are outlined in black and the two parts are divided by a black line: the boundary is
the middle of the dark rows directly above the edge found. The value is that boundary for the
part asked for (`part`); its interval is 2 px plus the calibration misfit plus half the dark line,
converted to %.
"""

import numpy as np

DARK = 110

SOLID = {
    "blue": lambda r, g, b: (b > 170) & (r < 90) & (g < 110),
    "red": lambda r, g, b: (r > 190) & (g < 90) & (b < 90),
}
HUE = {
    "blue": lambda r, g, b: (b > 150) & (b - r > 40),
    "red": lambda r, g, b: (r > 150) & (r - b > 40) & (r - g > 40),
}


def _runs(v):
    d = np.diff(np.concatenate([[0], np.asarray(v, int), [0]]))
    return list(zip(np.flatnonzero(d == 1).tolist(), np.flatnonzero(d == -1).tolist()))


def _longest(v):
    return max([e - s for s, e in _runs(v)] or [0])


def calibrate(image, y_labels):
    rgb = image[..., :3].astype(int)
    dark = rgb.mean(axis=2) < DARK
    H, W = dark.shape
    colrun = np.array([_longest(dark[:, c]) for c in range(W)])
    cols = np.flatnonzero(colrun > 0.4 * H)
    ya0 = int(cols[0])
    ya1 = int(cols[cols - ya0 < 0.02 * W].max()) + 1
    rowrun = np.array([_longest(dark[r]) for r in range(H)])
    rows = np.flatnonzero(rowrun > 0.4 * W)
    xa1 = int(rows.max()) + 1
    xa0 = int(rows[xa1 - rows < 0.02 * H].min())
    lw = max(ya1 - ya0, xa1 - xa0, 1)
    # the tick labels touch the ticks in panel A, so ticks are found in the single column 2 lw
    # left of the axis, which the ticks cross and the labels do not reach
    lw = max(ya1 - ya0, 1)  # the x axis merges with the bars' outlines, so its rows overstate lw
    probe = dark[:, max(ya0 - lw, 0)]
    yt = [(s + e - 1) / 2.0 for s, e in _runs(probe) if e - s < 4 * lw]
    yt = sorted(yt, reverse=True)
    if len(yt) != len(y_labels):
        raise RuntimeError(f"found {len(yt)} y ticks for {len(y_labels)} labels: {yt}")
    by, ay = np.polyfit(yt, y_labels, 1)
    mis = float(np.max(np.abs(np.array(y_labels) - (ay + by * np.array(yt))) / abs(by)))
    return dict(rgb=rgb, H=H, W=W, ya1=ya1, xa0=xa0, lw=lw, ay=float(ay), by=float(by), mis=max(mis, 0.5),
                top=int(min(yt)))


def read_bars(image, y_labels, color, part, xs):
    """part: 'solid' (top of the solid lower part) or 'bar' (top of the whole bar), for each bar
    of the series from left to right; xs: the category numbers to give them, in order."""
    cal = calibrate(image, y_labels)
    r, g, b = (cal["rgb"][..., i] for i in range(3))
    hue = HUE[color](r, g, b)
    solid = SOLID[color](r, g, b)
    top, bottom = max(cal["top"] - int(0.03 * cal["H"]), 0), cal["xa0"]
    plot_h = bottom - top
    colcount = hue[top:bottom, cal["ya1"]:].sum(axis=0)
    bars = [(s + cal["ya1"], e + cal["ya1"]) for s, e in _runs(colcount > 0.15 * plot_h) if e - s > 0.02 * cal["W"]]
    if len(bars) != len(xs):
        raise RuntimeError(f"found {len(bars)} {color} bars, expected {len(xs)}: {bars}")
    res = []
    for x, (c0, c1) in zip(xs, bars):
        q = (c1 - c0) / 4.0
        b0, b1 = int(c0 + q), int(c1 - q)
        fh = hue[top:bottom, b0:b1].mean(axis=1)
        fs = solid[top:bottom, b0:b1].mean(axis=1)
        bar_rows = np.flatnonzero(fh > 0.5)
        bar_top = int(bar_rows.min()) + top
        # the solid run rising from the x axis
        k = bottom - top - 1
        while k > 0 and fs[k] <= 0.85:  # skip the axis line itself
            k -= 1
            if bottom - top - 1 - k > 3 * cal["lw"]:
                break
        while k > 0 and fs[k - 1] > 0.85:
            k -= 1
        solid_top = k + top
        edge = solid_top if part == "solid" else bar_top
        # bars are outlined and the two parts divided by a dark line: the boundary is that line's middle
        dk = (cal["rgb"][top:bottom, b0:b1].mean(axis=2) < DARK).mean(axis=1)
        j = edge - top - 1
        n = 0
        while j >= 0 and dk[j] > 0.5:
            j -= 1
            n += 1
        row = edge - n / 2.0 if n else float(edge)
        err = 2.0 + cal["mis"] + n / 2.0
        y = cal["ay"] + cal["by"] * row
        dy = abs(cal["by"]) * err
        cx = (c0 + c1) / 2.0
        res.append({"x": float(x), "y": float(y), "lo": float(y - dy), "hi": float(y + dy), "px": [cx, float(row)],
                    "px_lo": row + err, "px_hi": row - err,
                    "note": f"{color} bar columns {c0}-{c1 - 1}: bar top row {bar_top}, solid part top row {solid_top}; read {part}"})
    return res
