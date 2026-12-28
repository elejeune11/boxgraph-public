"""Reading fig2b_diff: calibration, seeds and method in _fig2.py."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("bezanilla_fig2", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig2.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)


def read(image, at):
    return _f.read("fig2b_diff", image, at)
