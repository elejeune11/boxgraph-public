"""Fig. 13c (p. 21): curve C (curve B times the factor f)

Axes calibrated in _fig13.py from the tick marks (10 mV and 0.1 mA/cm2 grids, matched to the printed
labels); the curve is traced column by column from the seed points listed in read(), which only say which of the curves is meant; where it is merged with a marker, a letter or the other curve it is interpolated from clean columns nearby or left unread.
"""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig13", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig13.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)


def read(image, at):
    return _f.curve_at(image, at, [(-102, -0.687), (-88, -0.516), (-75, -0.387), (-62, -0.276), (-50, -0.172), (-35, -0.062)])
