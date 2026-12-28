"""Fig. 1, upper right (p. 3): see _records.py."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_records", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_records.py"))
_m = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_m)


def read(image, at):
    return _m.read(image, _m.GATING_TIMES, "fig1_Ig_NO3")
