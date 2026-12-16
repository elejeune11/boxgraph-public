# Variant of coronary_network with two evident misprints corrected (see model.yaml `corrections`):
# Eq. 2 with the 1.6e-3 prefactor (a plasma viscosity, in Pa*s) outside the braces, and the
# log-normal term of Eq. A3 subtracted. Everything else is the printed model's code.
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location(
    "cornelissen2002_coronary_network", Path(__file__).resolve().parent.parent / "coronary_network" / "model.py")
_net = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_net)

OPTS = {"viscosity": "corrected", "a_p50_sign": -1.0, "tmax_factor": 1.0}


def run(inputs, settings):
    return _net.solve(inputs, settings, OPTS)
