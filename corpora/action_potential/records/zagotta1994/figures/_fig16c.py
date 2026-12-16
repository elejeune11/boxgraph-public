"""Shared reading code for Fig. 16 C (PDF p. 29): relative Cole-Moore delay against holding
voltage. Filled markers of several shapes (circles, diamonds, squares, a triangle: different
patches, the legend does not say which is which), no error bars; a solid line (the model of
Fig. 7) and a dashed line (the model of Fig. 17). Calibration: _common.py (y ticks 0.0 to 1.0
pointing left, x ticks -120 to -40 pointing down).

Markers: the lines are at most 10 px deep (distance from paper) at 1200 dpi, markers 20 to 30
px; ink deeper than 16 px belongs to markers. A group of it is one marker unless it is more
than 1.5 times as tall as wide (markers of several patches stacked at one voltage): it is then
split at the peaks of its row-by-row greatest depth that are at least 30 px apart, each peak
one marker at the group's centre column. Two markers drawn on top of each other so that no
second peak shows cannot be told apart and count as one. A marker's centre is its deepest
pixels' centroid; the interval allows 5 px plus the calibration misfit.

Lines: read at x positions half-way between the 10 mV columns of markers. In a column the ink
runs inside the plot are listed from the top; the solid line is the topmost. The dashed line is
the next run below it; where the column falls in a gap of the dashes, the nearest column within
+/- 12 px that has a second run is used (the line moves less than 2 px over that span)."""
import importlib.util
from pathlib import Path

import numpy as np
from scipy import ndimage as ndi

_spec = importlib.util.spec_from_file_location("zag_common", Path(__file__).with_name("_common.py"))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)

Y_LABELS = [0.0, 0.2, 0.4, 0.6, 0.8, 1.0]
X_LABELS = [-120, -100, -80, -60, -40]


def calibrate(image):
    return F.Cal(image, Y_LABELS, X_LABELS)


def markers(image):
    cal = calibrate(image)
    edt = ndi.distance_transform_edt(cal.ink)
    inside = np.zeros_like(cal.ink)
    inside[:cal.xa1, cal.ya0:] = True
    lab, n = ndi.label((edt > 16) & inside)
    found = []
    for i, sl in enumerate(ndi.find_objects(lab), start=1):
        d = edt[sl] * (lab[sl] == i)
        R = float(d.max())
        if R < 19:
            continue
        h, w = sl[0].stop - sl[0].start, sl[1].stop - sl[1].start
        if h > 1.5 * w:
            prof = d.max(axis=1)
            peaks = []
            for r in np.argsort(-prof):
                if prof[r] < 19:
                    break
                if all(abs(r - p) >= 30 for p in peaks):
                    peaks.append(int(r))
            cc = np.nonzero(d >= R - 1.5)[1].mean() + sl[1].start
            for p in sorted(peaks):
                found.append(dict(row=float(p + sl[0].start), col=float(cc), R=float(prof[p]),
                                  note=f"one of {len(peaks)} markers stacked at this voltage" if len(peaks) > 1
                                  else "a tall group with one depth peak (markers drawn over each other, or a marker on the y axis)"))
        else:
            rr, cc = np.nonzero(d >= R - 1.5)
            found.append(dict(row=float(rr.mean() + sl[0].start), col=float(cc.mean() + sl[1].start), R=R, note=""))
    out = []
    for m in sorted(found, key=lambda m: (m["col"], m["row"])):
        r = F.marker_reading(cal, m, 5 + cal.mis, marker_err=5.0, bars=False, note=m["note"])
        out.append(r)
    return out


def line(image, at, which):
    cal = calibrate(image)
    out = []
    for x in at:
        c0 = int(round(cal.col(x)))
        got = None
        for dc in sorted(range(-12, 13), key=abs):
            rs = F.column_runs(cal, c0 + dc, min_len=3)
            if which == "solid" and rs:
                got = (dc, rs[0], len(rs))
                break
            if which == "dashed" and len(rs) >= 2:
                got = (dc, rs[1], len(rs))
                break
            if which == "solid":
                break
        if got is None:
            out.append({"x": x, "y": None, "note": "no run for this line in the column"})
            continue
        dc, (s, e), n = got
        r = F.curve_value(cal, x, s, e, 19, f"{which}: run {'1' if which == 'solid' else '2'} of {n}, rows {s}-{e - 1}"
                          + (f", column offset {dc} px" if dc else ""))
        r["px"][0] = float(c0 + dc)
        out.append(r)
    return out
