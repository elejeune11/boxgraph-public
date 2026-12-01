# Eq. 34 (models/vpl_eq34, loaded unchanged) as a function of time in the steady state: t is not used.
import importlib.util
import os

_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "vpl_eq34", "model.py")
_spec = importlib.util.spec_from_file_location("vpl_eq34_model", _path)
_m = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_m)


def run(inputs, settings):
    return _m.run({k: inputs[k] for k in ("Keq", "beta", "Fk", "theta", "T")}, settings)
