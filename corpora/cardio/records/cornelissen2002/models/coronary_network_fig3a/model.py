# Variant of coronary_network with the corrections of coronary_network_corrected and, in addition,
# the maximal active tension T*max of Eq. 4 at twice its printed size, the size that the curves of
# Fig. 3A and the data of Fig. 3B imply (see model.yaml `corrections`). Everything else is the
# printed model's code.
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location(
    "cornelissen2002_coronary_network", Path(__file__).resolve().parent.parent / "coronary_network" / "model.py")
_net = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_net)

OPTS = {"viscosity": "corrected", "a_p50_sign": -1.0, "tmax_factor": 2.0}


def run(inputs, settings):
    return _net.solve(inputs, settings, OPTS)
