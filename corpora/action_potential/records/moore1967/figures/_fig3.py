"""Fig. 3 (p. 4): families of current traces in cesium sea water at clamped
potentials +10 to +110 mV in 20 mV steps (the absolute potential printed at the
right of each trace); upper panel before, lower panel 2-3 min after 150 nM TTX
(axon 7-12-65).

Calibration by _traces.calibrate_panel on each panel's crop: the x axis is the
zero-current line with ticks hanging below it; only the long ticks (at least
50 px at 1200 dpi: the labelled 0, 1, 2, 3 ms; the short half-step ticks are
not) are numbered from the y axis in steps of 1 ms; the y ticks left of the y
axis are numbered from the x axis in steps of the printed 2 mA/cm2 (0 ... 8).

In each panel the six traces never cross after 0.2 ms, the highest being +110 mV
and the lowest +10 mV, so the trace at +V is read as the k-th separate trace from
the top (k = (110 - V) / 20) in columns that show exactly six traces
(_traces.level), inside a band from 0.2 mA/cm2 (above the x axis) to a top that
excludes the panel titles: 8.1 mA/cm2 before 1.7 ms (under the upper panel's
'7-12-65') and 9.9 mA/cm2 after it.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _traces as T  # noqa: E402


def calibrate(image):
    return T.calibrate_panel(image, x_step=1.0, y_step=2.0, x_below=True, x_lmin=50, y_cols=(0.0, 0.3))


def read_trace(image, at, mv, note):
    d, ax, xcal, ycal, _ = calibrate(image)
    xa, xb, _ = xcal
    low = T.value_band(ax, ycal, 0.2, 8.1, d.shape)
    high = T.value_band(ax, ycal, 0.2, 9.9, d.shape)

    def band(c):
        t = xa + xb * ax.u(c, ax.xrow(c))
        return low(c) if t < 1.7 else high(c)
    k = int(round((110 - mv) / 20.0))
    return T.level(d, ax, xcal, ycal, at, k, band, n_expected=6, note=note)
