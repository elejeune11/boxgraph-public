"""Fig. 2 (p. 4): current-voltage relations in lithium sea water, axon 7-16-65.

Calibration (all from the image): the axes are fitted as lines (_common.TiltedAxes;
the tilt here is small). The y ticks stand right of the y axis; the x axis is
0 mA/cm2 and the ticks are numbered from it in steps of the printed 2 (labels 6, 4,
2 above and -2 below; the -2 tick is under a marker and may be missed). The x axis
has one visible tick, +50 mV, hanging below it (the -50 mV tick is under the
-50 mV markers); the y axis stands at 0 mV, halfway between the printed -50 and
+50 labels, so the x scale is fitted on the y axis (0 mV) and the +50 tick. Its
misfit cannot be estimated from two marks, so the line half-width (3 px) is taken.

Markers: filled circles survive an opening of the dark pixels with a disk of 0.6
times their radius; open circles are enclosed holes of the size of their
interior. Points sit on 5 mV steps of the clamp, so markers are grouped by the
nearest 5 mV. In a group the upper filled marker is the late steady current Iss in
Li sea water and the lower the peak transient Ip; the upper open marker is Iss and
the lower Ip a few minutes after 100 nM TTX. A filled blob taller than 1.35 marker
heights is two overlapping markers and is split into an upper and a lower one,
each one marker radius inside the blob's ends. A lone open marker is Ip with TTX
when it is within 0.8 mA/cm2 of zero (the TTX Ip branch never leaves that band),
Iss with TTX otherwise; at -40 mV, where both TTX branches meet at one drawn open
circle, it is given to both. Markers overlapping another marker (a box more than
1.2 marker diameters) are read with an interval widened by a quarter diameter.
The legend markers (below -1.2 mA/cm2, right of +40 mV) are left out.
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _common as C  # noqa: E402


def calibrate(image):
    d = C.dark(image)
    H, W = d.shape
    yg = C.axis_col(d)[0]
    xg = C.axis_row(d)[0]
    ax = C.TiltedAxes(d, yg, list(range(int(0.05 * H), int(0.55 * H))) + list(range(int(0.68 * H), int(0.95 * H))),
                      xg, list(range(int(0.02 * W), int(0.12 * W))) + list(range(int(0.88 * W), int(0.98 * W))))
    r_meet = (ax.xa + ax.xs * ax.ya) / (1 - ax.xs * ax.ys)
    c_meet = ax.ycol(r_meet)
    u0 = ax.u(c_meet, r_meet)
    v0 = ax.v(c_meet, r_meet)
    yt = [r for r in ax.y_ticks(d, range(H), left=False, lmin=15, lmax=60) if abs(r - ax.xrow(ax.ycol(r))) > 60]
    yv = [ax.v(ax.ycol(r), r) for r in yt]
    ym = C.label_ticks(yv, v0, 2.0, sign=-1.0)
    xt = [c for c in ax.x_ticks(d, range(W), below=True, lmin=12, lmax=60) if abs(c - c_meet) > 100]
    xu = [ax.u(c, ax.xrow(c)) for c in xt]
    # the +50 tick: the candidate right of the origin nearest the y-tick spacing scale
    right = [u for u in xu if u > u0 + 200]
    if not right:
        raise ValueError("no +50 mV tick found")
    u50 = min(right, key=lambda u: abs(u - u0 - 0.6 * (W - u0)))
    xm = [(u0, 0.0), (u50, 50.0)]
    xa, xb, _ = C.fit([p for p, _ in xm], [v for _, v in xm])
    xmis = abs(xb) * 3.0
    ya, yb, ymis = C.fit([p for p, _ in ym], [v for _, v in ym])
    return d, ax, (xa, xb, xmis), (ya, yb, ymis), dict(xt=xm, yt=ym, u0=u0, v0=v0)


def markers(image):
    d, ax, (xa, xb, xmis), (ya, yb, ymis), info = calibrate(image)

    def val(c, r):
        return xa + xb * ax.u(c, r), ya + yb * ax.v(c, r)

    def inside(x, y):
        if not (-55 <= x <= 85 and -3.4 <= y <= 6.4):
            return False
        return not (x > 40 and y < -1.2)

    disks = [m for m in C.filled_disks(d, 16) if m["area"] >= 400]
    hmed = float(np.median([m["h"] for m in disks])) if disks else 34.0
    rad = hmed / 2.0
    split = []
    for m in disks:
        if m["h"] > 1.35 * hmed and m["w"] < 1.35 * hmed:
            top = m["r"] - m["h"] / 2.0
            bot = m["r"] + m["h"] / 2.0
            for r in (top + rad, bot - rad):
                split.append(dict(m, r=r, h=int(hmed), split=True))
        else:
            split.append(m)
    blobs = []
    for m in split:
        x, y = val(m["c"], m["r"])
        g = int(round(x / 5.0)) * 5
        if inside(x, y):
            blobs.append(dict(m, x=x, y=y, g=g))
    rings = []
    for m in C.rings(d, 0.4 * rad, 1.2 * rad):
        x, y = val(m["c"], m["r"])
        g = int(round(x / 5.0)) * 5
        if inside(x, y):
            rings.append(dict(m, x=x, y=y, g=g))
    return d, ax, (xa, xb, xmis), (ya, yb, ymis), rings, blobs, hmed


def read_series(image, series):
    d, ax, (xa, xb, xmis), (ya, yb, ymis), rings, blobs, hmed = markers(image)
    out = []
    for g in sorted(set(m["g"] for m in rings + blobs)):
        rg = sorted([m for m in rings if m["g"] == g], key=lambda m: m["r"])
        bg = sorted([m for m in blobs if m["g"] == g], key=lambda m: m["r"])
        pick, note = None, ""
        if series in ("iss_ctrl", "ip_ctrl"):
            if len(bg) >= 2:
                pick = bg[0] if series == "iss_ctrl" else bg[-1]
                note = "filled marker, %s of %d in its column" % ("upper" if series == "iss_ctrl" else "lower", len(bg))
                if pick.get("split"):
                    note += "; one of two overlapping filled markers split from one blob"
        else:
            if len(rg) >= 2:
                pick = rg[0] if series == "iss_ttx" else rg[-1]
                note = "open marker, %s of %d in its column" % ("upper" if series == "iss_ttx" else "lower", len(rg))
            elif len(rg) == 1:
                m = rg[0]
                if g <= -40:
                    pick = m
                    note = "one open marker where both TTX branches meet; given to both"
                elif (abs(m["y"]) < 0.8) == (series == "ip_ttx"):
                    pick = m
                    note = "lone open marker, classed by its distance from zero"
        if pick is None:
            continue
        half_px = 3.0
        if pick.get("split") or pick["h"] > 1.2 * hmed or pick["w"] > 1.2 * hmed:
            half_px += hmed / 4.0
            note += "; overlapping markers, interval widened by a quarter diameter"
        half = abs(yb) * half_px + ymis
        y = pick["y"]
        out.append({"x": float(pick["x"]), "y": float(y), "lo": float(y - half), "hi": float(y + half),
                    "px": [float(pick["c"]), float(pick["r"])],
                    "px_lo": float(pick["r"] - half / abs(yb)), "px_hi": float(pick["r"] + half / abs(yb)),
                    "note": note + "; x %.1f mV (5 mV step grid)" % pick["x"]})
    return sorted(out, key=lambda p: p["x"])
