"""Fig. 4 (p. 5): current-voltage relations in cesium sea water, axon 7-12-65.

Calibration (all from the image): the scan is turned by about 0.8 degrees, so the
axes are fitted as tilted lines (_common.TiltedAxes). The x ticks hang below the
x axis; the one where the y axis meets the x axis is 0 mV and the others are
numbered from it by their spacing in steps of the printed 20 mV (labels -40 ... 100;
the -40 tick is hidden under a marker). The y ticks stand left of the y axis; the x
axis is 0 mA/cm2 and the ticks are numbered from it in steps of the printed 2
(labels 2, 4, 6, 8). value = a + b * (position on the axis) is fitted on the ticks;
the misfit is the largest residual.

Markers: open markers are the enclosed holes of the size of a marker interior;
filled markers are what survives an opening of the dark pixels with a disk wider
than the dashes and lines (blobs of at least 1200 px and 40 px high, not on an
open marker, at least 48 px wide and filling 60% of their box unless merged, and
centred within 2 mV of a 10 mV step). Every marker lies on the 10 mV grid of the clamp steps, so markers
are grouped by the nearest 10 mV. Within a group the upper open marker is the late
steady current Iss in Cs sea water (open triangles, solid line) and the lower the
early transient INa (open circles, solid line); the upper filled marker is Iss with
150 nM TTX (filled dots, upper dashed line) and the lower INa with TTX (filled
triangles, lower dashed line). A group with only one open marker is classed by
size (circle interiors are larger than triangle interiors). A lone filled marker
above +0 mV is Iss with TTX when it lies above the INa circle of its group and INa
with TTX otherwise; at 0 mV and below the two TTX curves meet and a lone filled
marker is given to both, with a note. Merged blobs (wider than 75 px or taller than
70 px) are read at their centre with an interval of their half height.
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _common as C  # noqa: E402


def calibrate(image):
    d = C.dark(image)
    H, W = d.shape
    # guesses for where to look for the axis lines: the strongest column / row
    yg = C.axis_col(d)[0]
    xg = C.axis_row(d)[0]
    ax = C.TiltedAxes(d, yg, range(int(0.12 * H), int(0.75 * H)), xg, range(int(0.27 * W), int(0.98 * W)))
    xt = ax.x_ticks(d, range(W), below=True)
    yt = [r for r in ax.y_ticks(d, range(H), left=True) if r < ax.xrow(ax.ycol(r)) - 100]
    xu = [ax.u(c, ax.xrow(c)) for c in xt]
    yv = [ax.v(ax.ycol(r), r) for r in yt]
    # 0 mV: where the y axis meets the x axis; 0 mA/cm2: the x axis at the y axis
    r_meet = (ax.xa + ax.xs * ax.ya) / (1 - ax.xs * ax.ys)
    c_meet = ax.ycol(r_meet)
    u0 = ax.u(c_meet, r_meet)
    v0 = ax.v(c_meet, r_meet)
    xm = C.label_ticks(xu, u0, 20.0)
    ym = C.label_ticks(yv, v0, 2.0, sign=-1.0)
    xa, xb, xmis = C.fit([p for p, _ in xm], [v for _, v in xm])
    ya, yb, ymis = C.fit([p for p, _ in ym], [v for _, v in ym])
    return d, ax, (xa, xb, xmis), (ya, yb, ymis), dict(xt=xm, yt=ym, u0=u0, v0=v0)


def markers(image):
    d, ax, (xa, xb, xmis), (ya, yb, ymis), info = calibrate(image)

    def val(c, r):
        return xa + xb * ax.u(c, r), ya + yb * ax.v(c, r)

    def inside(x, y):
        if not (-45 <= x <= 115 and -0.4 <= y <= 8.5):
            return False
        return not (x < 0 and y > 1.2)  # labels and tick numbers left of the y axis

    rings = []
    for m in C.rings(d, 8, 22):
        x, y = val(m["c"], m["r"])
        if inside(x, y):
            rings.append(dict(m, x=x, y=y, g=int(round(x / 10.0)) * 10))
    blobs = []
    for m in C.filled_disks(d, 22):
        if m["area"] < 1200 or m["h"] < 40:
            continue
        merged = m["w"] > 75 or m["h"] > 70
        if not merged and (m["w"] < 48 or m["area"] < 0.6 * m["h"] * m["w"]):
            continue  # a letter of a label (narrow) or a marker outline fused with a line (hollow)
        if any(np.hypot(m["c"] - q["c"], m["r"] - q["r"]) < 40 for q in rings):
            continue
        x, y = val(m["c"], m["r"])
        g = int(round(x / 10.0)) * 10
        if inside(x, y) and abs(x - g) <= 2.0:  # a marker sits on a clamp step; line crossings need not
            blobs.append(dict(m, x=x, y=y, g=g))
    return d, ax, (xa, xb, xmis), (ya, yb, ymis), rings, blobs


def read_series(image, series):
    d, ax, (xa, xb, xmis), (ya, yb, ymis), rings, blobs = markers(image)
    out = []
    groups = sorted(set(m["g"] for m in rings + blobs))
    for g in groups:
        rg = sorted([m for m in rings if m["g"] == g], key=lambda m: m["r"])
        bg = sorted([m for m in blobs if m["g"] == g], key=lambda m: m["r"])
        pick, note = None, ""
        if series in ("iss_ctrl", "ina_ctrl"):
            if len(rg) >= 2:
                pick = rg[0] if series == "iss_ctrl" else rg[-1]
                note = "open marker, %s of %d in its column" % ("upper" if series == "iss_ctrl" else "lower", len(rg))
            elif len(rg) == 1:
                is_circle = rg[0]["area"] >= 640
                if (series == "ina_ctrl") == is_circle:
                    pick = rg[0]
                    note = "lone open marker, classed by size (interior %d px)" % rg[0]["area"]
        else:
            if len(bg) >= 2:
                pick = bg[0] if series == "iss_ttx" else bg[-1]
                note = "filled marker, %s of %d in its column" % ("upper" if series == "iss_ttx" else "lower", len(bg))
            elif len(bg) == 1:
                b = bg[0]
                if g <= 0 and g >= -30:
                    pick = b
                    note = "lone filled marker where the two TTX curves meet; given to both TTX series"
                elif g > 0:
                    circ = [m for m in rg if m["area"] >= 640]
                    if circ:
                        above = b["r"] < circ[0]["r"]
                        if (series == "iss_ttx") == above:
                            pick = b
                            note = "lone filled marker, %s the INa circle of its column" % ("above" if above else "below")
        if pick is None:
            continue
        half_px = 4.0
        if pick.get("w", 0) > 75 or pick.get("h", 0) > 70:
            half_px = max(half_px, pick["h"] / 2.0)
            note += "; merged blob (%dx%d px), interval is its half height" % (pick["w"], pick["h"])
        half = abs(yb) * half_px + ymis
        y = pick["y"]
        out.append({"x": float(pick["x"]), "y": float(y), "lo": float(y - half), "hi": float(y + half),
                    "px": [float(pick["c"]), float(pick["r"])],
                    "px_lo": float(pick["r"] - half / abs(yb)), "px_hi": float(pick["r"] + half / abs(yb)),
                    "note": note + "; x %.1f mV on the 10 mV step grid" % pick["x"]})
    return sorted(out, key=lambda p: p["x"])
