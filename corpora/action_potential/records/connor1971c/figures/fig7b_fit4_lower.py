"""Fig. 7B (p. 14): the filled circles and the circles with a dot (nearly solid in the scan), the fourth-power fits to the -34.5 and -38 mV currents; the two symbols are not told apart with certainty in the scan, so they are read as one set. Their cores are shallower than a disc's where the dot leaves paper or a curve passes through, so core_min is lowered and markers smaller than a full disc (radius 25 px) get an interval of a full radius.
See _fig7.py for the calibration and _marks.py for the markers; the picks only say which markers on the image belong to this reading."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig7", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig7.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)

PICKS = [(391, 274), (392, 400), (662, 882), (665, 1040), (941, 1417), (940, 1685), (1217, 1889), (1223, 2316), (1492, 2323)]


def read(image, at):
    return _f.read_symbols(image, "filled", PICKS, core_min=14, typical=25)
