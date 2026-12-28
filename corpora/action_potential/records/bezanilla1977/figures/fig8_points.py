"""Reading fig8_points: calibration, seeds and method in _fig8.py."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("bezanilla_fig8", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig8.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)


def read(image, at):
    return _f.read("fig8_points", image, at)
