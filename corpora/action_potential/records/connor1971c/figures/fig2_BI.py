"""Fig. 2 (p. 8): the open-circle line, B_I(V, oo). See _fig2.py and _cs.py."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig2", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig2.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)


def read(image, at):
    # the line is followed from its upper part; past the crossing with the filled-circle line
    # it is followed back from its last marker (the open circle near -20 mV)
    return _f.read_line(image, at, seed=[(853, 327), (1850, 2623)])
