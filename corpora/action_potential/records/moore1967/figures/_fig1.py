"""Fig. 1 (p. 3), top panel: current traces at one clamp step in artificial sea water,
every 15 s over 2 min after 150 nM TTX (axon 7-7-65).

Calibration (from the image): one vertical line is the y axis of both panels; the
time axis is the x axis of the lower panel, with ticks hanging below it; the tick
where the y axis meets it is 0 ms and the others are numbered from it in steps of
the printed 1 ms (labels 0 ... 6). The two panels share the time base (one y axis
line, curves starting together). The upper panel's y ticks stand left of the
axis above the lower panel; they are matched in order, top to bottom, to the
printed labels 2, 1, 0, -1. Both axes are fitted as lines (_common.TiltedAxes);
value = a + b * position is fitted on the ticks and the misfit is the largest
residual. Traces are read as envelopes (_traces.py) in the band between the 2
and -1 ticks, right of the axis.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _common as C  # noqa: E402
import _traces as T  # noqa: E402


def calibrate(image):
    d = C.dark(image)
    H, W = d.shape
    yg = C.axis_col(d)[0]
    xg = C.axis_row(d, (int(0.7 * H), H))[0]
    ax = C.TiltedAxes(d, yg, range(int(0.05 * H), int(0.6 * H)), xg, range(int(0.2 * W), int(0.9 * W)))
    xt = ax.x_ticks(d, range(W), below=True, lmin=20, lmax=140)
    xu = [ax.u(c, ax.xrow(c)) for c in xt]
    r_meet = (ax.xa + ax.xs * ax.ya) / (1 - ax.xs * ax.ys)
    u0 = ax.u(ax.ycol(r_meet), r_meet)
    xm = C.label_ticks(xu + [u0], u0, 1.0)
    xcal = C.fit([p for p, _ in xm], [v for _, v in xm])
    # y ticks of the upper panel: above the lower panel's top (its axis top is the
    # gap in the y axis line between the panels)
    yt = sorted(ax.y_ticks(d, range(H), left=True, lmin=25, lmax=200))
    yt = [r for r in yt if r < 0.66 * H]

    def on_axis(r):  # a tick touches the axis line: ink on the axis just below or above it
        c = int(round(ax.ycol(r)))
        return d[int(r) + 5:int(r) + 40, c - 4:c + 5].any(axis=1).mean() > 0.8 or \
            d[int(r) - 40:int(r) - 5, c - 4:c + 5].any(axis=1).mean() > 0.8
    yt = [r for r in yt if on_axis(r)]
    yv = [ax.v(ax.ycol(r), r) for r in yt]
    labels = [2.0, 1.0, 0.0, -1.0]
    if len(yv) != 4:
        raise ValueError("expected 4 y ticks in the upper panel, found %d" % len(yv))
    ycal = C.fit(yv, labels)
    return d, ax, xcal, ycal, yt


def read_top(image, at, which, note):
    d, ax, xcal, ycal, yt = calibrate(image)
    top, bottom = yt[0] - 40, yt[-1] + 60
    left = ax.ycol(top) + 25

    def band(c):
        return (top, bottom) if c > left else (top, top)
    return T.envelope(d, ax, xcal, ycal, at, which, band, note=note)
