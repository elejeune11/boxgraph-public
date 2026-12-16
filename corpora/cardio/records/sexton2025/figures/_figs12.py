"""Fig. S12 (p. 61): 3D FSI waveforms at the midpoints of vessels 10-50 (rows) of the closed-loop network
of Fig. 5G: volumetric flow rate (uL/s), average pressure (Pa) and average wall displacement (cm), against
nominal time (columns). Two series per panel, dense markers joined by a line: blue circles (Y = 1e5),
orange squares (Y = 5e4). The figure is an embedded raster.

Each reading is one panel and series, named by its wrapper file: figs12_<measure>_v<vessel>_<blue|orange>.py.

Calibration: frame lines (dark < 170: the raster greys the lower frame to about 150; the grid is about
200; runs over 45 % of the crop). y ticks: dark runs (< 170) of at least
8 of the 12 px left of the frame, matched in order to the printed labels in YLABELS (bottom first; the
count must match). x ticks: the 6 dark runs below the frame, matched to 0.0, 0.2, ..., 1.0. Only the
bottom row prints these labels; the panels above share the same columns and the same six tick positions
(stated in every note). Straight-line fits; the misfit widens every interval.

The legend (top right, framed in light grey) covers the curves' peaks in several panels and holds a
swatch of each colour. Its left border is the leftmost light-grey vertical run in the top third of the box
that starts at least 4 px below the top frame (grid lines start at the frame), is 5-30 % of the box
tall and ends on a light row running right from it for 40 % of the width (the legend's lower edge; a
grid line broken by markers has none); the rectangle from there to the right frame and down to the run's end (plus 4 px) is left out of
the colour masks, so a curve under the legend is not read there.

Values: the markers overlap into a continuous band, and each series is a function of time, so a column
holds one run of the series' colour (within 70 of the plotting library's standard blue or orange; the
raster blurs them); no tracing is needed. The value is the run's centre (the centre of all its pieces,
when the other series splits it); the interval is the whole run (a marker's height, or a steep stretch of
several markers) plus the misfit. Where the other series is drawn over this one, an adjoining run of the
other colour may hide part of it, and the interval extends over that run; a run that reaches the
legend's lower edge may continue under it, and the interval extends to the top frame. A column with no
pixels of the series (hidden) gives no value.
"""

import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _common as C  # noqa: E402
import _curves as K  # noqa: E402

BLUE, ORANGE = (31, 119, 180), (255, 127, 14)


def _r(a, b, s):
    n = int(round((b - a) / s))
    return [round(a + k * s, 6) for k in range(n + 1)]


YLABELS = {
    ("flow", 10): _r(0.04, 0.09, 0.01), ("flow", 20): _r(0.03, 0.08, 0.01), ("flow", 30): _r(0.08, 0.18, 0.02),
    ("flow", 40): _r(0.04, 0.09, 0.01), ("flow", 50): _r(0.03, 0.08, 0.01),
    ("pressure", 10): _r(250, 600, 50), ("pressure", 20): _r(250, 600, 50), ("pressure", 30): _r(150, 325, 25),
    ("pressure", 40): _r(250, 500, 50), ("pressure", 50): _r(250, 550, 50),
    ("disp", 10): _r(-3e-4, 3e-4, 1e-4), ("disp", 20): _r(-3e-4, 3e-4, 1e-4), ("disp", 30): _r(-2e-4, 1.5e-4, 5e-5),
    ("disp", 40): _r(-2e-4, 1.5e-4, 5e-5), ("disp", 50): _r(-4e-4, 3e-4, 1e-4),
}

def _axes(image, measure, vessel):
    rows, cols = C.frame(image, 170, 0.45)
    yc, xr, top, right = cols[0], rows[-1], rows[0], cols[-1]
    labels = YLABELS[(measure, vessel)]
    yt = [t[0] for t in C.ticks_on_vertical(image, yc[1], yc[2], "out", 12, top[1] - 5, xr[2] + 5, 170, 8)]
    if len(yt) != len(labels):
        raise RuntimeError(f"expected {len(labels)} y ticks, found {yt}")
    ax_y = C.Axis(sorted(yt, reverse=True), labels)
    xt = [t[0] for t in C.ticks_on_horizontal(image, xr[1], xr[2], "out", 12, yc[2] + 3, right[1] - 3, 170, 8)]
    if len(xt) != 6:
        raise RuntimeError(f"expected 6 x ticks, found {xt}")
    ax_x = C.Axis(xt, [0.0, 0.2, 0.4, 0.6, 0.8, 1.0])
    # the legend: its left border is a light-grey vertical run that starts a few px below the top frame
    # (grid lines start at the frame) and is 5-30 % of the box tall; the legend spans from there to the
    # right frame and down to the run's end
    img = image[..., :3].astype(int)
    g = img.mean(axis=2)
    light = (g > 170) & (g < 240) & (np.ptp(img, axis=2) < 14)
    hbox = xr[1] - top[2]
    legend = None
    width = right[1] - yc[2]

    def bottom_edge(c, r):  # a light row running right from the border for 40 % of the width
        for rr in range(r - 3, r + 3):
            seg = light[rr, c: c + int(0.4 * width)]
            if seg.mean() > 0.8:
                return True
        return False

    for c in range(yc[2] + 10, right[1] - 10):
        for s, e in C.runs(light[top[2] + 1: top[2] + hbox // 3, c]):
            if s >= 4 and 0.05 * hbox <= e - s <= 0.3 * hbox and bottom_edge(c, top[2] + e):
                legend = (c, top[2] + 1 + e)
                break
        if legend is not None:
            break
    box = (yc[2] + 1, top[2] + 1, right[1], xr[1])
    return ax_x, ax_y, box, legend


def _mask(image, colour, box, legend):
    m = K.mask_of(image, colour, 70, box)
    if legend is not None:
        m[: legend[1] + 4, legend[0] - 4:] = False
    return m


def read_named(image, at, filename):
    _, measure, vessel, which = os.path.splitext(os.path.basename(filename))[0].split("_")
    vessel = int(vessel[1:])
    ax_x, ax_y, box, legend = _axes(image, measure, vessel)
    if legend is None:
        raise RuntimeError("legend not found")
    colour, other = (BLUE, ORANGE) if which == "blue" else (ORANGE, BLUE)
    m = _mask(image, colour, box, legend)
    o = _mask(image, other, box, legend)
    out = []
    for xv in at:
        x = float(xv)
        pc = ax_x.pix(x)
        col = int(np.floor(pc))
        rs = C.column_runs(m, col)
        if not rs:
            out.append({"x": x, "y": None, "note": "no pixels of this series in this column (hidden under the other series or the legend)"})
            continue
        top, bot = min(s for s, _ in rs), max(e for _, e in rs)
        note = []
        if len(rs) > 1:
            note.append(f"{len(rs)} pieces of this colour in the column (split by the other series): the interval spans them")
        # the other series drawn over this one hides part of it: extend over an adjoining run of the other colour
        for s, e in C.column_runs(o, col):
            if 0 <= top - e <= 3:
                top = s
                note.append("the other series adjoins above: the interval extends over it")
            if 0 <= s - bot <= 3:
                bot = e
                note.append("the other series adjoins below: the interval extends over it")
        if col >= legend[0] - 4 and top <= legend[1] + 6:
            top = box[1]
            note.append("the run reaches the legend's lower edge: the interval extends up to the top frame")
        mine = [(s + e) / 2.0 for s, e in rs]
        centre = (min(s for s, _ in rs) + max(e for _, e in rs)) / 2.0 if len(rs) > 1 else mine[0]
        lo_px, hi_px = top - 0.5 - ax_y.misfit, bot + 0.5 + ax_y.misfit
        lo, hi = sorted((ax_y.val(lo_px), ax_y.val(hi_px)))
        note.append(f"run of {bot - top} px (a marker, or a steep stretch of markers); misfits x {ax_x.misfit:.2f}, y {ax_y.misfit:.2f} px")
        note.append("x ticks matched to the bottom row's labels 0.0-1.0")
        out.append({"x": x, "y": float(ax_y.val(centre)), "lo": float(lo), "hi": float(hi), "px": [pc, centre],
                    "px_lo": hi_px, "px_hi": lo_px, "note": "; ".join(note)})
    return out
