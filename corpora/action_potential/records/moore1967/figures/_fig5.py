"""Fig. 5 (p. 6): current traces in potassium sea water before (solid) and a few
minutes after 100 nM TTX (dashed), labelled by the applied step (140, 120, 90 mV);
axon 7-14-65. The caption says the base line drifted during the experiment.

Calibration (from the image): axes fitted as lines (_common.TiltedAxes). The x
ticks hang below the x axis; the long ones (at least 80 px at 1200 dpi) are the
labelled ones and are numbered from the tick where the y axis meets the x axis
(0 ms) in steps of the printed 1 ms (labels 0 ... 4); the short ticks between are
half steps and are not used. The y ticks stand left of the y axis and are
numbered from the x axis (0 mA/cm2) in steps of the printed 1 (labels 1 ... 5).
value = a + b * position fitted on the ticks; misfit the largest residual.

Each reading is an envelope (_traces.py) inside a band of current values chosen
so that only the named trace or pair of traces is in it at the times read: the
band is given in mA/cm2 and turned into rows with the calibration.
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
    xg = C.axis_row(d, (int(0.6 * H), H))[0]
    ax = C.TiltedAxes(d, yg, range(int(0.1 * H), int(0.8 * H)), xg, range(int(0.55 * W), int(0.98 * W)))
    r_meet = (ax.xa + ax.xs * ax.ya) / (1 - ax.xs * ax.ys)
    c_meet = ax.ycol(r_meet)
    u0 = ax.u(c_meet, r_meet)
    v0 = ax.v(c_meet, r_meet)
    xt = ax.x_ticks(d, range(int(c_meet) + 40, W), below=True, lmin=80, lmax=160)
    xu = [ax.u(c, ax.xrow(c)) for c in xt]
    xm = C.label_ticks(xu + [u0], u0, 1.0)
    yt = [r for r in ax.y_ticks(d, range(H), left=True, lmin=25, lmax=160) if r < r_meet - 60]
    yv = [ax.v(ax.ycol(r), r) for r in yt]
    ym = C.label_ticks(yv, v0, 1.0, sign=-1.0)
    xcal = C.fit([p for p, _ in xm], [v for _, v in xm])
    ycal = C.fit([p for p, _ in ym], [v for _, v in ym])
    return d, ax, xcal, ycal, dict(xt=xm, yt=ym)


def read_band(image, at, which, ylo, yhi, note):
    d, ax, xcal, ycal, _ = calibrate(image)
    ya, yb, _ = ycal
    v_lo = (yhi - ya) / yb  # row coordinate of the top of the band (larger current)
    v_hi = (ylo - ya) / yb

    def band(c):
        # the band's rows in column c: carry the axis coordinates v to rows along the x axis tilt
        r0 = v_lo + ax.xs * (c - ax.ycol(v_lo))
        r1 = v_hi + ax.xs * (c - ax.ycol(v_hi))
        return max(0, r0), min(d.shape[0], r1)
    return T.envelope(d, ax, xcal, ycal, at, which, band, note=note)
