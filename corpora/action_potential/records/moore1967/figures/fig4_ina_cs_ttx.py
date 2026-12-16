"""Fig. 4 (p. 5): early transient current INa with 150 nM TTX (filled triangles, lower dashed line). See _fig4.py."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig4", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig4.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)


def read(image, at):
    return _f.read_series(image, "ina_ttx")
