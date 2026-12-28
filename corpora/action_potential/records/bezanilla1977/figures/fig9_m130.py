"""Reading fig9_m130: calibration, seeds and method in _fig9.py."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("bezanilla_fig9", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig9.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)


def read(image, at):
    return _f.read("fig9_m130", image, at)
