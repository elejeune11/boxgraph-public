"""Second, independent reading of Fig. 5a (p. 7): the record after the prepulse to -212 mv.

Read as the time (msec) at which the record crosses given current levels (ma/cm^2).
Everything comes from the image; the only values typed in are the axis labels that
were matched to the marks: 0, 0.5 and 1.0 msec under the time axis, 10 and 5 ma/cm^2
at the two dashes left of the current axis.

Calibration
  time     the three marks that hang below the time axis, one straight line through
           them (the marks are not evenly spaced, so the largest residual of that
           line is part of every interval);
  current  the two dashes, 10 and 5; the zero is not drawn and follows from them;
  tilt     the time axis is followed along its length; levels of current are taken
           parallel to it and times perpendicular to it. The whole tilt correction
           of a point is added to its interval, since the traces need not share the
           tilt of the hand-drawn axis.

The record
  Along the line of a current level the rising records are seven separate strokes.
  The -212 mv record is the last of them (the label leader of -212 ends on the
  rightmost record). A level at which the group does not hold seven strokes is not
  read.
"""
import numpy as np

T_LABELS = [0.0, 0.5, 1.0]        # msec, the labels under the three marks
I_LABELS = [10.0, 5.0]            # ma/cm^2, the labels at the two dashes, top first
N_RECORDS = 7


def _runs(flags, offset=0):
    idx = np.flatnonzero(flags)
    if idx.size == 0:
        return []
    breaks = np.flatnonzero(np.diff(idx) > 1)
    starts = np.concatenate(([idx[0]], idx[breaks + 1]))
    ends = np.concatenate((idx[breaks], [idx[-1]]))
    return [(int(a) + offset, int(b) + offset) for a, b in zip(starts, ends)]


def _calibrate(gray, dark):
    h, w = dark.shape
    # the time axis: the longest dark row of the lower third
    lower = 2 * h // 3
    r0 = lower + int(np.argmax(dark[lower:, :].sum(axis=1)))
    cols = np.flatnonzero(dark[r0 - 3:r0 + 4, :].any(axis=0))
    c_left, c_right = int(cols.min()), int(cols.max())
    # thickness of the axis line, then the marks: columns dark well below it
    thick = int(np.median(dark[r0 - 30:r0 + 31, c_left:c_right + 1].sum(axis=0)))
    below = dark[r0 + thick + 12:r0 + thick + 48, :].sum(axis=0)
    marks = [m for m in _runs(below > 24) if m[1] - m[0] < 40]
    if len(marks) != len(T_LABELS):
        raise ValueError(f"expected {len(T_LABELS)} time marks, found {len(marks)}")
    mark_cols = np.array([(a + b) / 2.0 for a, b in marks])
    # the axis line itself, column by column, away from the marks
    cs, rs = [], []
    for c in range(c_left + 20, c_right - 20, 8):
        if np.min(np.abs(mark_cols - c)) < 30:
            continue
        seg = np.flatnonzero(dark[r0 - 30:r0 + 31, c])
        if seg.size and seg.max() - seg.min() < 3 * thick:
            cs.append(c)
            rs.append(r0 - 30 + (seg.min() + seg.max()) / 2.0)
    slope, icpt = np.polyfit(cs, rs, 1)            # row of the axis = icpt + slope * column
    # time against the column on the axis
    k, t0 = np.polyfit(mark_cols, T_LABELS, 1)
    t_misfit = float(np.max(np.abs(k * mark_cols + t0 - np.array(T_LABELS))))
    # the dashes: short horizontal strokes just left of the zero mark
    a, b = int(mark_cols[0]) - 50, int(mark_cols[0]) - 8
    full = dark[:r0 - 200, a:b].mean(axis=1) > 0.8
    dashes = [d for d in _runs(full) if d[1] - d[0] < 40]
    if len(dashes) != len(I_LABELS):
        raise ValueError(f"expected {len(I_LABELS)} current dashes, found {len(dashes)}")
    dash_rows = np.array([(p + q) / 2.0 for p, q in dashes])
    dash_col = (a + b) / 2.0
    g, i0 = np.polyfit(dash_rows, I_LABELS, 1)     # current = i0 + g * row (at the dashes' column)
    return {"slope": slope, "icpt": icpt, "k": k, "t0": t0, "t_misfit": t_misfit,
            "g": g, "i0": i0, "dash_col": dash_col,
            "dash_half": max(q - p + 1 for p, q in dashes) / 2.0}


def _last_record(gray, dark, row, c_from):
    """Centre (darkness-weighted) and width of the last of the seven records on one row."""
    runs = [r for r in _runs(dark[row, c_from:], c_from)]
    if not runs:
        return None
    group = [runs[0]]
    for r in runs[1:]:
        if r[0] - group[-1][1] > 200:      # the labels and leaders lie far to the right
            break
        group.append(r)
    if len(group) != N_RECORDS or any(q - p > 60 for p, q in group):
        return None
    p, q = group[-1]
    seg = 255.0 - gray[row, p - 3:q + 4]
    centre = float((seg * np.arange(p - 3, q + 4)).sum() / seg.sum())
    return centre, q - p + 1


def read(image, at):
    gray = np.asarray(image, dtype=float)[:, :, :3].mean(axis=2)
    thr = (np.percentile(gray, 1) + np.median(gray)) / 2.0
    dark = gray < thr
    cal = _calibrate(gray, dark)
    slope, k = cal["slope"], cal["k"]
    c_from = int(round((0.15 - cal["t0"]) / k))    # right of the initial transients
    out = []
    for level in at:
        row_at_dash = (level - cal["i0"]) / cal["g"]
        col = None
        row = row_at_dash
        fit = None
        for _ in range(3):                          # the level's row depends on the column (tilt)
            rr = int(round(row))
            rows, cols, widths = [], [], []
            for r in range(rr - 16, rr + 17, 4):
                found = _last_record(gray, dark, r, c_from)
                if found is not None:
                    rows.append(r)
                    cols.append(found[0])
                    widths.append(found[1])
            if len(rows) < 6:
                fit = None
                break
            b, a = np.polyfit(rows, cols, 1)        # column of the record = a + b * row
            fit = (a, b, float(np.mean(widths)),
                   float(np.max(np.abs(np.array(cols) - (a + b * np.array(rows))))))
            col = a + b * row
            row = row_at_dash + slope * (col - cal["dash_col"])
        if fit is None:
            out.append({"x": level, "y": None,
                        "note": "the seven records are not separate strokes at this level"})
            continue
        a, b, width, scatter = fit
        col = a + b * row
        axis_row = cal["icpt"] + slope * col
        tilt_shift = slope * (row - axis_row)       # columns, from the point down to the axis
        t = k * (col + tilt_shift) + cal["t0"]
        # interval: misfit of the time marks, half the stroke, the scatter of the stroke about
        # its local line, the dashes' half thickness carried through the record's slope,
        # and the whole tilt correction
        half = (cal["t_misfit"]
                + k * (width / 2.0 + scatter + abs(b) * cal["dash_half"] + abs(tilt_shift)
                       + abs(b) * abs(slope * (col - cal["dash_col"]))))
        out.append({"x": level, "y": float(t), "lo": float(t - half), "hi": float(t + half),
                    "px": [float(col), float(row)],
                    "note": f"last of {N_RECORDS} strokes on the level; time marks misfit "
                            f"{cal['t_misfit']:.4f} msec; axis tilt {slope:.4f}"})
    return out
