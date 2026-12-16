"""Shared reading code for the two box plots of taylor2023 (Fig. 3, Suppl. fig. 1).

Everything is found in the image: the y axis line (longest dark column), the x axis line (longest dark row),
the y tick labels (text rows left of the y axis; the plots have labels but no tick marks, so each label's
vertical centre is taken as its value's row and the labels are matched bottom to top to the printed values),
and the two boxes (rows with a long dark horizontal run right of the axis: top edge, median, bottom edge),
then the whisker caps (short dark horizontal runs on each box's centre column above and below it).
Intervals: half the drawn line thickness plus twice the RMS misfit of the label calibration, in data units.
"""
import numpy as np

DARK = 70  # grey level below which a pixel is line or text; the grey box fill (~100-130) stays above it
AXIS = 160  # for the axis lines and labels only (an axis may be dark grey, ~70-110)


def _runs(mask):
    """Runs of True in a 1-D boolean array as (start, end) inclusive."""
    out, start = [], None
    for i, v in enumerate(mask):
        if v and start is None:
            start = i
        elif not v and start is not None:
            out.append((start, i - 1))
            start = None
    if start is not None:
        out.append((start, len(mask) - 1))
    return out


def _longest_run(mask):
    r = _runs(mask)
    if not r:
        return 0, None
    best = max(r, key=lambda t: t[1] - t[0])
    return best[1] - best[0] + 1, best


def calibrate(image, ylabels):
    g = np.asarray(image, dtype=float)
    if g.ndim == 3:
        g = g[..., :3].mean(axis=2)
    d = g < DARK
    da = g < AXIS  # axis lines and label text, which may be drawn in dark grey
    h, w = d.shape
    # y axis: the column (in the left half) with the most dark pixels
    axis_x = int(np.argmax(da[:, : w // 2].sum(axis=0)))
    # x axis: the row with the longest dark run right of the y axis
    rowlen = [_longest_run(da[r, axis_x:])[0] for r in range(h)]
    axis_y = int(np.argmax(rowlen))
    # labels: the band of columns just left of the axis, up to the first gap of 25 empty columns
    # (which separates the right-aligned labels from the rotated axis title)
    colany = da[:axis_y + 60, :].any(axis=0)
    x = axis_x - 8
    while x > 0 and not colany[x]:
        x -= 1
    empty = 0
    x_right = x
    while x > 0 and empty < 25:
        empty = empty + 1 if not colany[x] else 0
        x -= 1
    x_left = x + 25
    left = da[: axis_y + 60, x_left: x_right + 1]
    rows = _runs(left.any(axis=1))
    rows = [r for r in rows if r[1] - r[0] >= 10]
    if len(rows) != len(ylabels):
        raise ValueError(f"found {len(rows)} label rows, expected {len(ylabels)}")
    centres = sorted(((a + b) / 2 for a, b in rows), reverse=True)  # bottom first
    vals = sorted(ylabels)
    A = np.vstack([centres, np.ones(len(centres))]).T
    coef, *_ = np.linalg.lstsq(A, np.array(vals), rcond=None)
    resid = np.array(vals) - A @ coef
    rms = float(np.sqrt(np.mean(resid ** 2)))
    return {"g": g, "d": d, "axis_x": axis_x, "axis_y": axis_y, "a": float(coef[0]), "b": float(coef[1]),
            "rms": rms, "labels": list(zip(centres, vals))}


def _val(cal, row):
    return cal["a"] * row + cal["b"]


def boxes(cal):
    """The boxes left to right: each a dict of x0, x1, xc and the line rows (centre, thickness)."""
    d = cal["d"]
    ax, ay = cal["axis_x"], cal["axis_y"]
    region = d[: ay - 5, ax + 10:]
    # horizontal segments longer than 150 px
    segs = []
    for r in range(region.shape[0]):
        for a, b in _runs(region[r]):
            if b - a >= 150:
                segs.append((r, a + ax + 10, b + ax + 10))
    # group by x extent (each box's top, median and bottom share their ends)
    groups = []
    for r, a, b in segs:
        for gp in groups:
            if abs(gp["x0"] - a) < 30 and abs(gp["x1"] - b) < 30:
                gp["rows"].append(r)
                break
        else:
            groups.append({"x0": a, "x1": b, "rows": [r]})
    out = []
    for gp in sorted(groups, key=lambda t: t["x0"]):
        lines = _runs(np.isin(np.arange(ay), gp["rows"]))
        lines = [((a + b) / 2, b - a + 1) for a, b in lines]
        if len(lines) != 3:
            continue  # not a box (the significance brace, text)
        out.append({"x0": gp["x0"], "x1": gp["x1"], "xc": (gp["x0"] + gp["x1"]) / 2, "lines": sorted(lines)})
    return out


def _cap(cal, box, side):
    """The whisker cap: a short horizontal run centred on the box centre, beyond the box edge."""
    d = cal["d"]
    xc = int(round(box["xc"]))
    top, bottom = box["lines"][0], box["lines"][-1]
    if side == "hi":
        rows = range(int(top[0] - top[1]) - 1, 0, -1)
    else:
        rows = range(int(bottom[0] + bottom[1]) + 1, cal["axis_y"] - 5)
    caprows = []
    for r in rows:
        n, run = _longest_run(d[r, xc - 200: xc + 200])
        if n >= 40:
            caprows.append(r)
        elif caprows:
            break
    if not caprows:
        return None
    return ((caprows[0] + caprows[-1]) / 2, len(caprows))


def read_boxes(image, at, ylabels, which):
    cal = calibrate(image, ylabels)
    bx = boxes(cal)
    out = []
    for x in at:
        i = int(round(float(x))) - 1
        if i < 0 or i >= len(bx):
            out.append({"x": x, "y": None, "note": f"no box number {i + 1} found ({len(bx)} found)"})
            continue
        b = bx[i]
        if which == "q3":
            row, th = b["lines"][0]
        elif which == "median":
            row, th = b["lines"][1]
        elif which == "q1":
            row, th = b["lines"][2]
        else:
            cap = _cap(cal, b, "hi" if which == "whisker_hi" else "lo")
            if cap is None:
                out.append({"x": x, "y": None, "note": "no whisker cap found"})
                continue
            row, th = cap
        y = _val(cal, row)
        half = abs(cal["a"]) * (th / 2 + 1) + 2 * cal["rms"]
        out.append({"x": x, "y": y, "lo": y - half, "hi": y + half, "px": [b["xc"], row],
                    "px_lo": row + th / 2, "px_hi": row - th / 2,
                    "note": f"{which} line centre row {row:.1f}, {th} px thick; label calibration "
                            f"{cal['a']:.4f} per px, RMS misfit {cal['rms']:.2f} over {len(cal['labels'])} labels"})
    return out
