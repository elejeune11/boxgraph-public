"""Fig. 6 (p. 13): the filled squares on the lower trace, the two-time-constant prediction (-18 mV). At 200 and 250 msec the filled circle and square coincide in one blob, read here.
See _fig6.py for the calibration (scale bars; origin at the frame lines, assumed) and _marks.py for the markers; the picks only say which markers on the image belong to this reading."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig6", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig6.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)

PICKS = [(938, 2774), (1337, 2598), (1740, 2447), (2147, 2322), (2539, 2214), (2938, 2120), (3340, 2054)]


def read(image, at):
    return _f.read_symbols(image, "filled", PICKS, reach=20)
