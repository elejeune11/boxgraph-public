# Current of the coupled model with inactivation less the current with kappa = lambda = 0.
import importlib.util
import os

_p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "coupled_channel", "model.py")
_s = importlib.util.spec_from_file_location("bezanilla_coupled_channel", _p)
_base = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_base)


def run(inputs, settings):
    without = dict(inputs, kappa=0.0, lam=0.0)
    return {"D": _base.run(inputs, {})["I"] - _base.run(without, {})["I"]}
