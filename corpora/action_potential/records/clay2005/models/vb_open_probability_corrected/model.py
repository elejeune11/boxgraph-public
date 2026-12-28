# Variant of vb_open_probability: Eqs. A.2 and A.3 as the diagram of p. 71 gives them.
import importlib.util
from pathlib import Path

_s = importlib.util.spec_from_file_location("clay2005_vbo", Path(__file__).parent.parent / "vb_open_probability" / "model.py")
P = importlib.util.module_from_spec(_s)
_s.loader.exec_module(P)


def run(inputs, settings):
    return P.open_probability(inputs, False)
