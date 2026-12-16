"""Fig. 10A (p. 19): the circles, the response computed from eqns. (9) for this cell.
See _fig10.py for the calibration (scale bars; t from the step onset in C, V and I from their
levels before the stimulus) and _marks.py for the markers; the picks only say which markers on the image belong to this reading."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig10", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig10.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)

PICKS = [(297, 655), (509, 1107), (802, 1434), (995, 1646), (1265, 1878), (1338, 1317), (1378, 1049), (1416, 824), (1459, 708), (1523, 602), (1608, 628), (1723, 628), (1845, 602), (2039, 564), (2239, 538), (2432, 494), (2624, 443)]


def read(image, at):
    return _f.read_circles(image, PICKS, dmin=18, dmax=45, reach=20)
