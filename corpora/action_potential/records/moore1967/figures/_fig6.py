"""Fig. 6 (p. 7): slow current traces. Upper: K sea water, labelled by the applied
step (90, 75, 60 mV; axon 7-14-65). Centre: the same axon in K sea water with
100 nM TTX (55, 85, 75, 65 mV). Lower: Rb sea water with 150 nM TTX (axon
8-11-65), labelled by absolute potential (-35, -65, -55, -45 mV).

Each panel is its own crop, calibrated by _traces.calibrate_panel: the time axis
is the zero-current line; its ticks (5 and 10 ms standing above it in the upper
and centre panels; 20, 40, 60 ms hanging below it in the lower panel) are numbered
from the y axis (t = 0) in steps of the printed 5 or 20 ms; the y ticks left of
the y axis are numbered from the time axis in steps of the printed 1 or 0.4
mA/cm2. Traces are read inside bands of current values where only the named
traces lie at the times read: as the k-th separate trace from the top
(_traces.level, with the number of traces the band must show) or as an envelope.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _traces as T  # noqa: E402

PANELS = {
    "upper": dict(x_step=5.0, y_step=1.0, x_below=False),
    "centre": dict(x_step=5.0, y_step=1.0, x_below=False),
    "lower": dict(x_step=20.0, y_step=0.4, x_below=True),
}


def calibrate(image, panel="upper"):
    return T.calibrate_panel(image, **PANELS[panel])


def read_level(image, at, panel, ylo, yhi, k, n, note):
    d, ax, xcal, ycal, _ = calibrate(image, panel)
    band = T.value_band(ax, ycal, ylo, yhi, d.shape)
    return T.level(d, ax, xcal, ycal, at, k, band, n_expected=n, note=note)


def read_env(image, at, panel, ylo, yhi, which, note):
    d, ax, xcal, ycal, _ = calibrate(image, panel)
    band = T.value_band(ax, ycal, ylo, yhi, d.shape)
    return T.envelope(d, ax, xcal, ycal, at, which, band, note=note)
