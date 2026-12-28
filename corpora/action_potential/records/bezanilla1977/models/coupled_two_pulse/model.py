# Channels not yet inactivated (neither x1z nor h2) at the end of the conditioning pulse.
import importlib.util
import os

_p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "coupled_channel", "model.py")
_s = importlib.util.spec_from_file_location("bezanilla_coupled_channel", _p)
_base = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_base)


def run(inputs, settings):
    x = _base.states(inputs, inputs["t"])
    return {"r": float(x[0] + x[1] + x[2] + x[3])}
