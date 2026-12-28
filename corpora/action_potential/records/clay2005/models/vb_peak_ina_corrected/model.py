# Variant of vb_peak_ina: Eqs. A.2 and A.3 as the diagram of p. 71 gives them.
import importlib.util
from pathlib import Path

_s = importlib.util.spec_from_file_location("clay2005_vb", Path(__file__).parent.parent / "vb_peak_ina" / "model.py")
B = importlib.util.module_from_spec(_s)
_s.loader.exec_module(B)


def run(inputs, settings):
    return B.peak(inputs, settings, False)
