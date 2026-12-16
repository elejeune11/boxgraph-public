"""Fig. 3C (p. 3): medians of the inactivation rate kappa, boxes 1-5 left to right (D23-37,
D25-33, D28-34, ShB, 2x31-71). y ticks 0 ... 3000 1/s. A stray dot of the scan left of the ShB
box is dropped by the minimum box width.
See _box.py and _box2.py for the method."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_box2", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_box2.py"))
_b = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_b)


def read(image, at):
    return _b.read_panel(image, at, ['0', '500', '1000', '1500', '2000', '2500', '3000'])
