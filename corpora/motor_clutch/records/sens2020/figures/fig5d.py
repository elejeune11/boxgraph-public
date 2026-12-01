"""Fig. 5D (p. 6): dimensionless front velocity v_front bar against sigma_m bar (black dots joined by a
thin line), r_on = 10, alpha_1 bar = 500, v_p bar = 100.

x sigma_m bar: major ticks (30 px; no minor ticks) labelled 520, 540, 560, 580. y v_front bar: major
ticks (30 px; minor 18 px) labelled 4, 2, -2, -4, -6; the tick under the x axis line (0) is hidden,
so the regular run of major ticks found is -2, -4, -6 and the crossing of the axes (0, in line with
their spacing) is added as a mark. The y axis crosses the x axis near sigma_m bar = 514, not at 0.
Dots: the black mask is eroded by a disc wider than the joining line and the dashes of the vertical
line, leaving the dot cores; cores that are not round (letters) or much larger than the typical
dot (two dots touching) are not read.
"""
import importlib.util
import os

import numpy as np

_spec = importlib.util.spec_from_file_location("sens2020_axes", os.path.join(os.path.dirname(__file__), "_sens.py"))
S = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(S)


def read(image, at):
    from scipy import ndimage
    xax, xl, _ = S.calibrate(image, "x", 520.0, 20.0, major=(26, 34), side=1)
    # y: every major tick, numbered by whole spacings from the x axis line (value 0); the labels
    # 4, 2, -2, -4, -6 sit at 2 per spacing
    yl = S.axis_line(image, "y")
    st = [s[0] for s in S.tick_strokes(image, "y", yl) if 26 <= s[1] <= 34 and s[2] == 2]
    x0 = (xl[0] + xl[1]) / 2.0 + 0.5
    sp = float(np.min(np.diff(sorted(st))))
    marks = [(p, -2.0 * round((p - x0) / sp)) for p in st] + [(x0, 0.0)]
    yax = S.Axis(marks)
    m = S.color_mask(image, "black")
    rad = 9
    yy, xx = np.mgrid[-rad:rad + 1, -rad:rad + 1]
    core = ndimage.binary_erosion(m, structure=(xx * xx + yy * yy) <= rad * rad)
    bl = [b for b in S.blobs(core, 20, 10 ** 6, box=(yl[1] + 20, image.shape[1], 0, image.shape[0]))
          if 0.7 <= b[3] / b[4] <= 1.4]
    typical = float(np.median([b[2] for b in bl]))
    out = []
    for b in bl:
        if not (0.5 * typical <= b[2] <= 1.6 * typical):
            continue
        out.append(S.marker_point(xax, yax, b, f"dot core after erosion by a disc of radius {rad} px"))
    return sorted(out, key=lambda q: q["x"])
