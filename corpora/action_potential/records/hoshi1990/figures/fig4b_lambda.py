"""Fig. 4B (p. 4), panel O <- I: medians of the return rate from inactivation lambda for ShB and
the five deletions, boxes 1-6 left to right (ShB, D14-40, D6-60, D6-57, D6-46, D6-9). y ticks
0 ... 600 1/s. See _box.py for the method."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_box", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_box.py"))
_b = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_b)


def read(image, at):
    return _b.read_panel(image, at, ["0", "100", "200", "300", "400", "500", "600"])
