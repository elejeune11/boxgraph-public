"""Fig. 10C (p. 19): the current stimulus, as the change from its I = 0 level.
See _fig10.py for the calibration (scale bars; t from the step onset in C, V and I from their
levels before the stimulus) and _cs.py for following the line, one seed per level."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig10", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig10.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)

SEEDS = [(186, 4018, -150, -3), (885, 4272, 3, 487), (2085, 3478, 492, 1300)]


def read(image, at):
    return _f.read_current(image, at, SEEDS)
