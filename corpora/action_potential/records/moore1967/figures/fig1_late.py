"""Fig. 1 (p. 3), top: the late steady current, where all traces before and in TTX coincide (upper envelope). See _fig1.py."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig1", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig1.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)


def read(image, at):
    return _f.read_top(image, at, "high", "late steady level shared by all traces")
