# N(t) = N_tot (1 - exp(-kf(F) t)), kf from the Arrhenius law with the exponent divided by kBT
# (model arrhenius_refolding_kT).
import importlib.util
import math
import os

_here = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location(
    "_arrhenius_kT_rate", os.path.join(_here, "..", "arrhenius_refolding_kT", "model.py"))
_kf = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_kf)


def run(inputs, settings):
    kf = _kf.run({k: inputs[k] for k in ("kf0", "L0", "Lc", "A", "kT", "F")}, {})["kf"]
    return {"N": inputs["N_tot"] * (1.0 - math.exp(-kf * inputs["t"]))}
