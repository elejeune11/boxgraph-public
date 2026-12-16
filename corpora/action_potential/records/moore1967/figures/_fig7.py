"""Fig. 7 (p. 7): current traces in 1/2 Na + 1/2 K sea water at about 30 s intervals
after 100 nM TTX (axon 7-14-65). Caption: "The lowest curve is the voltage-clamped
axon membrane current before the addition of 100 nM tetrodotoxin."

Calibration by _traces.calibrate_panel: the time axis is the zero-current line,
with ticks standing above it at the printed 5 and 10 ms, numbered from the y axis
(t = 0) in steps of 5 ms; the y ticks left of the y axis are evenly spaced at half
the printed label step (labels 0, -1, -2 every other tick), so they are numbered
from the time axis in steps of 0.5 mA/cm2. Traces are read as envelopes in bands
of current values (_traces.envelope).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _traces as T  # noqa: E402


def calibrate(image):
    # the 5 ms tick stands where the traces cross the axis: only runs reaching at
    # least 60 px above the axis count, so the sloping traces next to it do not
    return T.calibrate_panel(image, x_step=5.0, y_step=0.5, x_below=False, y_cols=(0.0, 0.3), x_lmin=60, x_lmax=220)


def read_env(image, at, ylo, yhi, which, note):
    d, ax, xcal, ycal, _ = calibrate(image)
    band = T.value_band(ax, ycal, ylo, yhi, d.shape)
    return T.envelope(d, ax, xcal, ycal, at, which, band, note=note)
