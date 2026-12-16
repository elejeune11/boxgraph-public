"""Fig. 13a (p. 21): curve A (fitted by eye to the crosses, sea water)

Axes calibrated in _fig13.py from the tick marks (10 mV and 0.1 mA/cm2 grids, matched to the printed
labels); the curve is traced column by column from the seed points listed in read(), which only say which of the curves is meant; where it is merged with a marker, a letter or the other curve it is interpolated from clean columns nearby or left unread.
"""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig13", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig13.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)


def read(image, at):
    return _f.curve_at(image, at, [(-131, -0.53), (-125, -0.405), (-116, -0.204), (-95, 0.264), (-80, 0.588), (-72.2, 0.757), (-66, 0.874), (-48, 0.999), (-36, 0.842)])
