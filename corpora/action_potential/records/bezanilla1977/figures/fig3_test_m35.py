"""Reading fig3_test_m35: calibration, seeds and method in _fig3.py."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("bezanilla_fig3", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig3.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)


def read(image, at):
    return _f.read("fig3_test_m35", image, at)
