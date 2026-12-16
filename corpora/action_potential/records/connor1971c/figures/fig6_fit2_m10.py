"""Fig. 6 (p. 13): the open squares on the upper trace, the two-time-constant prediction (-10 mV).
See _fig6.py for the calibration (scale bars; origin at the frame lines, assumed) and _marks.py for the markers; the picks only say which markers on the image belong to this reading."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig6", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig6.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)

PICKS = [(538, 2759), (938, 2174), (1338, 1577), (1746, 1094), (2142, 757), (2543, 489), (2942, 274), (3343, 182)]


def read(image, at):
    return _f.read_symbols(image, "open", PICKS, dmin=18, dmax=40, reach=20)
