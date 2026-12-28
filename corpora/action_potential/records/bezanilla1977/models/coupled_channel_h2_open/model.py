# The coupled model with current through both open states, x1 and h2.
import importlib.util
import os

_p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "coupled_channel", "model.py")
_s = importlib.util.spec_from_file_location("bezanilla_coupled_channel", _p)
_base = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_base)


def run(inputs, settings):
    x = _base.states(inputs, inputs["t"])
    return {"I": float((x[3] + x[5]) * inputs["Ibar"])}
