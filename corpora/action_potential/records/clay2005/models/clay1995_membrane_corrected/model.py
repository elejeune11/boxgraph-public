# Variant of clay1995_membrane: the constant term of dp_1/dt is +l21, as the scheme C1 - C2 - O requires.
import importlib.util
from pathlib import Path

_s = importlib.util.spec_from_file_location("clay2005_c95", Path(__file__).parent.parent / "clay1995_membrane" / "model.py")
C = importlib.util.module_from_spec(_s)
_s.loader.exec_module(C)


def run(inputs, settings):
    return C.simulate(inputs, settings, 1.0)
