# Variant of vb_near_threshold: Eqs. A.2 and A.3 as the diagram of p. 71 gives them.
import importlib.util
from pathlib import Path

_s = importlib.util.spec_from_file_location("clay2005_vbn", Path(__file__).parent.parent / "vb_near_threshold" / "model.py")
W = importlib.util.module_from_spec(_s)
_s.loader.exec_module(W)


def run(inputs, settings):
    return W.simulate(inputs, settings, False)
