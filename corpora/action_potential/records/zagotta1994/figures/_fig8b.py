"""Shared reading code for Fig. 8 B (PDF p. 20): normalized Po from tail currents (filled circles,
the data of Fig. 3 A) and from peak currents during the pulse (unfilled circles), both with error
bars, and two smooth model curves (upper: tail; lower: pulse). Calibration: _common.py (y ticks
0.0 to 1.0 pointing left, the 0.0 tick being the x axis line extended left; x ticks -60 to 0
pointing down).

Unfilled circles. At 1200 dpi they are rings of outer radius about 27 px and stroke about 8 px,
with the error bar's stem (about 8 px wide) drawn through them, which splits the white inside
into two half-discs. Those are found as holes (paper enclosed by ink): 120 to 900 px, 18 to 44
px tall, 6 to 24 px wide. Two such holes side by side, 4 to 16 px apart (the stem), at the same
height and of the same size are one circle: its centre column is the middle of the stem between
them, its centre row the middle of their joint height. Filled circles and curves enclose no such
pair. A circle whose inside a curve or another marker crosses no longer encloses two clean half-
holes and is not read (most of those below -38 mV, where the open and filled circles overlap).
The centre is placed to about 3 px; with the misfit that is its interval. Its bar is followed
from the centre (_common.py), counting the ring as the marker, downward only: above the open
circles lie the filled circles of the same voltage, whose lower bars share the stem's column,
so the upper end is taken as the mirror of the lower (the paper's bars are symmetric wherever
both ends show).

The pulse curve is the lower of the two curves where they are apart (above about -36 mV); it
is the bottom-most ink run in a column half-way between the data columns."""
import importlib.util
from pathlib import Path

from scipy import ndimage as ndi

_spec = importlib.util.spec_from_file_location("zag_common", Path(__file__).with_name("_common.py"))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)

Y_LABELS = [0.0, 0.2, 0.4, 0.6, 0.8, 1.0]
X_LABELS = [-60, -40, -20, 0]
R_OUT = 27


def calibrate(image):
    return F.Cal(image, Y_LABELS, X_LABELS)


def open_circles(image):
    cal = calibrate(image)
    ink = cal.ink
    holes = ndi.binary_fill_holes(ink) & ~ink & cal.interior(pad=4)
    lab, n = ndi.label(holes)
    halves = []
    for i, sl in enumerate(ndi.find_objects(lab), start=1):
        m = lab[sl] == i
        h, w = m.shape
        a = int(m.sum())
        if 120 <= a <= 900 and 18 <= h <= 44 and 6 <= w <= 24:
            halves.append((sl[0].start, sl[0].stop, sl[1].start, sl[1].stop, a))
    halves.sort(key=lambda t: t[2])
    used, out = set(), []
    for i, L in enumerate(halves):
        for j, Rt in enumerate(halves):
            if i == j or i in used or j in used:
                continue
            gap = Rt[2] - L[3]
            if 4 <= gap <= 16 and abs((L[0] + L[1]) - (Rt[0] + Rt[1])) <= 12 and \
                    abs((L[1] - L[0]) - (Rt[1] - Rt[0])) <= 12:
                used |= {i, j}
                rc = (min(L[0], Rt[0]) + max(L[1], Rt[1]) - 1) / 2.0
                cc = (L[3] + Rt[2] - 1) / 2.0
                hh = max(L[1], Rt[1]) - min(L[0], Rt[0])
                m = dict(row=rc, col=cc, R=float(R_OUT))
                out.append(F.marker_reading(cal, m, 3 + cal.mis, marker_err=3.0, stop=(0, cal.xa0 - 1),
                                            note=f"open circle from its two inner half-holes ({hh} px tall)",
                                            only="bottom"))
    return sorted(out, key=lambda r: r["x"])


def pulse_curve(image, at):
    cal = calibrate(image)
    out = []
    for x in at:
        # runs shorter than 12 px are bar caps of the neighbouring markers (8-10 px thick), not
        # the curve (14 px line)
        rs = F.column_runs(cal, cal.col(x), min_len=12)
        if len(rs) < 2:
            out.append({"x": x, "y": None, "note": f"{len(rs)} ink runs: the two curves are not apart here"})
            continue
        s, e = rs[-1]
        out.append(F.curve_value(cal, x, s, e, 14, f"bottom-most of {len(rs)} runs, rows {s}-{e - 1}"))
    return out
