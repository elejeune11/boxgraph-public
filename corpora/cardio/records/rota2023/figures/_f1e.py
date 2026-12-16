"""Fig. 1(e) (PDF p. 3): network mean radius with muVES (y, um) against REAVER (x, um), 30 images,
three series: blue crosses (branch average, RP = 1), green open circles (branch average, RP = 3),
orange open triangles (length-weighted average). Plot limits (about 16) are not labelled at the
low ends; 60 is labelled at the right and top frame lines. See _rota.py for the calibration.

Markers. Each series is a colour mask (MATLAB's default blue (0, 114, 189), green (119, 172, 48)
and orange (217, 83, 25)), the legend box left out. Open circles and triangles are filled
(their holes, and gaps closed by a 9 px closing first, so an outline crossed by another marker
stays closed); crosses are dilated into blobs by a 9 px closing. The shape is then taken from the
isolated markers (the template), and each group of overlapping markers is split into the number
of templates whose union best matches it (see _rota.disks). The centre is the centroid of the
filled shape: for a triangle the plotted point may be the centre of its bounding box instead,
a sixth of its height away; that is added to the interval.
"""
import importlib.util
from pathlib import Path

import numpy as np
from scipy import ndimage as ndi

_spec = importlib.util.spec_from_file_location("rota_fig", Path(__file__).with_name("_rota.py"))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)

X_LABELS = [20, 30, 40, 50, 60]
Y_LABELS = [20, 25, 30, 35, 40, 45, 50, 55, 60]


def mask(image, series):
    im = image[..., :3].astype(int)
    r, g, b = im[..., 0], im[..., 1], im[..., 2]
    if series == "blue":
        return F.blue(image)
    if series == "green":
        return (g - r > 30) & (g - b > 60) & (g > 110)
    return (r > 170) & (r - g > 70) & (r - b > 110)


def read_series(image, series):
    # the y tick at 20 is covered by the markers near x = 17: y ticks are matched from 60 down
    cal = F.calibrate_box(image, X_LABELS, Y_LABELS, ends=(False, True, False, True), y_every="high")
    m = mask(image, series)
    m = ndi.binary_closing(m, structure=np.ones((5, 5), bool))
    leg = F.legend_box(cal)
    extra = 0.0
    if series == "orange":
        # the plotted point may be the triangle's bounding-box centre, not its centroid
        e0, f0, e1, f1 = (int(v) for v in leg)
        sub = m[f0:f1, e0:e1]
        lab, n = ndi.label(sub)
        sl = max(ndi.find_objects(lab), key=lambda s: (s[0].stop - s[0].start) * (s[1].stop - s[1].start))
        extra = (sl[0].stop - sl[0].start) / 6.0
    return F.outline_markers(cal, m, leg, total_min=0.88, open_min=OPEN_MIN, extra_err=extra)


# markers here are drawn densely over each other: a marker is accepted when 30% of its strokes are
# not explained by markers already taken (and 90% are in ink)
OPEN_MIN = 0.3
