"""Reading current traces as envelopes (shared by Figs. 1, 5, 6 and 7 of moore1967).

A family of current traces cannot be told apart curve by curve where they
overlap, but the caption or the labels often name the extreme one: "the lowest
curve was the current pattern prior to the addition of tetrodotoxin", or the
uppermost trace at early times. At each time read, the columns within `win`
pixels of the time are searched inside a band of rows (the plot area minus labels);
in each the extreme dark pixel (lowest for which='low', highest for 'high') is the
outer edge of the outermost trace. Dark runs shorter than 6 px (specks) are
ignored. The outermost edge over the window is used (a dotted or dashed trace has
gaps, where a column shows the next trace instead); the trace centre is that edge
moved inward by half the line width (the median height of the dark run at the
edge, over all times read, at most 20 px). Where three or more columns of the
window show that trace (edges within 15 px of the outermost), a line through
their edges gives the edge at the time itself. The 95% interval adds the half line
width, 2 px, the calibration misfit, and half the spread of the edge over the
window's columns on the same trace (the slope). k-th level reading (which='level', k):
the k-th separate trace from the top in the column, each trace a dark run.
"""
import numpy as np

from _common import column_runs


def calibrate_panel(image, x_step, y_step, x_below, row_range=(0.0, 1.0), x_lmin=15, x_lmax=120, y_lmin=15,
                    y_lmax=160, y_cols=(0.0, 0.6)):
    """A panel whose time axis is the zero-current line and whose y axis is t = 0.

    The y axis is the strongest dark column in the left part (y_cols, fractions of
    the width); the x axis the strongest dark row within row_range (fractions of the
    height). Both are fitted as lines (_common.TiltedAxes). x ticks (below or above
    the x axis) are numbered from the y axis in steps of x_step, y ticks (left of the
    y axis) from the x axis in steps of y_step, the spacing being the one that
    numbers most ticks consecutively (_common.label_ticks); value = a + b * position
    is fitted on them, and the misfit is the largest residual."""
    import _common as C
    d = C.dark(image)
    H, W = d.shape
    yg = C.axis_col(d, (int(y_cols[0] * W), int(y_cols[1] * W)))[0]
    xg = C.axis_row(d, (int(row_range[0] * H), int(row_range[1] * H)))[0]
    ax = C.TiltedAxes(d, yg, range(int(row_range[0] * H) + 5, int(row_range[1] * H) - 5),
                      xg, range(int(yg) + 60, int(0.9 * W)))
    r_meet = (ax.xa + ax.xs * ax.ya) / (1 - ax.xs * ax.ys)
    c_meet = ax.ycol(r_meet)
    u0 = ax.u(c_meet, r_meet)
    v0 = ax.v(c_meet, r_meet)
    xt = ax.x_ticks(d, range(int(c_meet) + 40, W), below=x_below, lmin=x_lmin, lmax=x_lmax)
    xu = [ax.u(c, ax.xrow(c)) for c in xt]
    xm = C.label_ticks(xu + [u0], u0, x_step)
    yt = [r for r in ax.y_ticks(d, range(int(row_range[0] * H), int(row_range[1] * H)), left=True,
                                lmin=y_lmin, lmax=y_lmax) if abs(r - r_meet) > 15]
    yv = [ax.v(ax.ycol(r), r) for r in yt]
    ym = C.label_ticks(yv + [v0], v0, y_step, sign=-1.0)
    xcal = C.fit([p for p, _ in xm], [v for _, v in xm])
    ycal = C.fit([p for p, _ in ym], [v for _, v in ym])
    return d, ax, xcal, ycal, dict(xt=xm, yt=ym)


def value_band(ax, ycal, ylo, yhi, shape):
    """Rows of a band of current values ylo..yhi, as a function of column."""
    ya, yb, _ = ycal
    v_top = (yhi - ya) / yb
    v_bot = (ylo - ya) / yb

    def band(c):
        r0 = v_top + ax.xs * (c - ax.ycol(v_top))
        r1 = v_bot + ax.xs * (c - ax.ycol(v_bot))
        return max(0, r0), min(shape[0], r1)
    return band


def envelope(d, ax, xcal, ycal, at, which, band, win=24, note=""):
    xa, xb, xmis = xcal
    ya, yb, ymis = ycal
    raw = []
    for t in at:
        u = (float(t) - xa) / xb  # axis coordinate of the time
        c0, r0 = ax.to_px(u, ax.xrow(u))
        hits = []
        for c in range(max(0, int(round(c0)) - win), min(d.shape[1], int(round(c0)) + win + 1)):
            # rows of the band in this column (band given as a function of column)
            lo, hi = band(c)
            col = d[int(lo):int(hi), c]
            runs = [(a, b) for a, b in column_runs(col) if b - a + 1 >= 6]  # specks of the scan are shorter
            if not runs:
                continue
            if which == "low":
                a, b = runs[-1]
                edge = b + int(lo)
            else:
                a, b = runs[0]
                edge = a + int(lo)
            hits.append((abs(c - c0), c, edge, b - a + 1))
        raw.append((t, c0, hits))
    widths = [min(h, key=lambda z: z[0])[3] for _, _, h in raw if h]
    lw = float(np.median(widths)) if widths else 10.0
    lw = min(lw, 20.0)
    out = []
    for t, c0, hits in raw:
        if not hits:
            out.append({"x": float(t), "y": None, "note": "no ink near this time"})
            continue
        # the outermost edge over the window (a dotted or dashed trace has gaps, where
        # the column shows the next trace instead); its spread over the columns on the
        # same trace (within 15 px of it) is the slope over the window
        _, c, edge, _ = (max if which == "low" else min)(hits, key=lambda z: (z[2], -z[0]) if which == "low" else (z[2], z[0]))
        same = [(h[1], h[2]) for h in hits if abs(h[2] - edge) <= 15]
        spread = (max(e for _, e in same) - min(e for _, e in same)) / 2.0
        if len(set(cc for cc, _ in same)) >= 3:
            k, a0 = np.polyfit([cc for cc, _ in same], [e for _, e in same], 1)
            edge = a0 + k * c0  # the edge at the time itself, on a line through the trace's columns
            c = c0
        centre = edge - lw / 2.0 if which == "low" else edge + lw / 2.0
        half_px = lw / 2.0 + spread + 2.0
        uc = ax.u(c, centre)
        vc = ax.v(c, centre)
        y = ya + yb * vc
        half = abs(yb) * half_px + ymis
        out.append({"x": float(t), "y": float(y), "lo": float(y - half), "hi": float(y + half),
                    "px": [float(c), float(centre)], "px_lo": float(centre - half_px), "px_hi": float(centre + half_px),
                    "note": (note + "; " if note else "") + "%s edge at column %.0f (t %.3f), line width %.0f px"
                    % ("lower" if which == "low" else "upper", c, xa + xb * uc, lw)})
    return out


def level(d, ax, xcal, ycal, at, k, band, n_expected=None, win=6, note=""):
    """The k-th trace from the top (k = 0, 1, ...) at each time, each trace a dark run
    of the column; with n_expected, a column with another number of runs is not read."""
    xa, xb, xmis = xcal
    ya, yb, ymis = ycal
    out = []
    for t in at:
        u = (float(t) - xa) / xb
        c0, _ = ax.to_px(u, ax.xrow(u))
        best = None
        for c in sorted(range(int(round(c0)) - win, int(round(c0)) + win + 1), key=lambda c: abs(c - c0)):
            lo, hi = band(c)
            runs = [(a + int(lo), b + int(lo)) for a, b in column_runs(d[int(lo):int(hi), c]) if b - a + 1 >= 3]
            if n_expected is not None and len(runs) != n_expected:
                continue
            if len(runs) > k:
                best = (c, runs)
                break
        if best is None:
            out.append({"x": float(t), "y": None, "note": "the traces could not be separated near this time"})
            continue
        c, runs = best
        a, b = runs[k]
        centre = (a + b) / 2.0
        half_px = (b - a + 1) / 2.0 + 2.0
        y = ya + yb * ax.v(c, centre)
        half = abs(yb) * half_px + ymis
        out.append({"x": float(t), "y": float(y), "lo": float(y - half), "hi": float(y + half),
                    "px": [float(c), float(centre)], "px_lo": float(centre - half_px), "px_hi": float(centre + half_px),
                    "note": (note + "; " if note else "") + "trace %d of %d from the top at column %d" % (k + 1, len(runs), c)})
    return out
