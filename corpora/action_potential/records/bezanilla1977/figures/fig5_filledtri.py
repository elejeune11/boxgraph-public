"""Reading fig5_filledtri: calibration, seeds and method in _fig5.py."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("bezanilla_fig5", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig5.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)


def read(image, at):
    return _f.read("fig5_filledtri", image, at)
