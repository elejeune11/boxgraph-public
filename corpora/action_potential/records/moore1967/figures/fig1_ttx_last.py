"""Fig. 1 (p. 3), top: the uppermost trace at early times, the last record after 2 min in 150 nM TTX (upper envelope). See _fig1.py."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig1", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig1.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)


def read(image, at):
    return _f.read_top(image, at, "high", "uppermost trace: the most blocked record (2 min TTX)")
