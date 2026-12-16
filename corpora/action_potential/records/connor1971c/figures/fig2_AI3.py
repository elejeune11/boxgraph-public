"""Fig. 2 (p. 8): the filled-circle line, A_I^3(V, oo). See _fig2.py and _cs.py."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig2", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig2.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)


def read(image, at):
    # followed from seeds on the line (upper part; then markers lower down, each kept only over
    # an x range of its own, so none can wander onto the open-circle line at the crossing)
    return _f.read_line(image, at, seed=[(2550, 817), (2023, 1580, -17, -12), (1917, 1790, -21.8, -17),
                                         (1577, 2583, -40, -22)])
