"""Fig. 7 (p. 7): the uppermost of the late inward traces (the most TTX-exposed record): upper envelope below -0.15 mA/cm2. See _fig7.py."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig7", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig7.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)


def read(image, at):
    return _f.read_env(image, at, -1.0, -0.15, "high", "uppermost late trace")
