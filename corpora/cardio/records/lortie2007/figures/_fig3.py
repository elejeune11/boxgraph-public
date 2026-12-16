"""Fig. 3 (PDF p. 4): time-activity curves for one subject, four panels (13N-ammonia rest and
stress, 82Rb rest and stress). Activity in Bq/cc against time in minutes; the y labels
0-4 carry the axis multiplier "x 10^4", so they are 0, 10000, ..., 40000 Bq/cc. Calibration,
dot finding and line reading are in _lortie.py.

- blue dots: the myocardial time-activity curve measured with PET (read_dots: the blue mask
  eroded by 5 px keeps the dots and drops the thin blue model line);
- red line: arterial blood (read_line on a pale-red mask, see arterial()). Where the red runs
  above the top of the axis (the 82Rb bolus peak) it is clipped by the plot box and is left
  out; where it lies on the x axis (before the bolus) it is not found and left out; where it
  is near vertical the interval grows with the run's height.
"""
import importlib.util
from pathlib import Path

import numpy as np

_spec = importlib.util.spec_from_file_location("lortie_fig", Path(__file__).with_name("_lortie.py"))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)

X_LABELS = [0, 2, 4, 6, 8]
Y_LABELS = [0, 10000, 20000, 30000, 40000]


def dots(image):
    cal = F.calibrate(image, X_LABELS, Y_LABELS)
    return F.read_dots(image, cal, "blue")


def arterial(image, at):
    cal = F.calibrate(image, X_LABELS, Y_LABELS)
    # the arterial line is thin and pale (RGB from about 183, 142, 146 down to 185, 167, 165 at
    # its core): R exceeds both G and B by over 12 and the pixel is not paper (grey under 225);
    # the blue line, grey axes and white paper do not pass
    im = image[..., :3].astype(int)
    mask = (im[..., 0] - np.maximum(im[..., 1], im[..., 2]) > 12) & (im.mean(axis=2) < 225)
    out = F.read_line(image, cal, mask, at, half=2)
    # positions where the line runs off the top of the plot (clipped at 40000) or is not found
    # (under the x axis at early times) are left out
    top_row = min(cal["yt"])  # the 40000 tick, top of the plot box
    return [p for p in out if p.get("y") is not None and p["px_lo"] > top_row + 2]
