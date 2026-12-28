"""Fig. 3B, the return to -60 mV (p. 5): see _records.py."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_records", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_records.py"))
_m = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_m)


def read(image, at):
    return _m.read(image, at, "fig3b_off")
