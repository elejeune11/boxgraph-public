"""Fig. 6 (p. 13): the filled circles by the lower trace, the fourth-power prediction (-18 mV). At 200 and 250 msec the circle cannot be told from the square (see fig6_fit2_m18) and is not read.
See _fig6.py for the calibration (scale bars; origin at the frame lines, assumed) and _marks.py for the markers; the picks only say which markers on the image belong to this reading."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig6", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig6.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)

PICKS = [(938, 2853), (1340, 2662), (2538, 2153), (2936, 2044), (3343, 1989)]


def read(image, at):
    return _f.read_symbols(image, "filled", PICKS, reach=20)
