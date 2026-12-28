# Ibar m^3 h less the same with h fixed at 1.
import importlib.util
import os

_p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "hh_m3h", "model.py")
_s = importlib.util.spec_from_file_location("bezanilla_hh_m3h", _p)
_base = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_base)


def run(inputs, settings):
    fixed = dict(inputs, alpha_h=1.0, beta_h=0.0, h0=1.0)
    return {"D": _base.run(inputs, {})["I"] - _base.run(fixed, {})["I"]}
