# Variant of k_system_eq3: the same equations, with lambdabar_N taken per ms (the printed number
# applied directly to the ms time scale of C dV/dt) instead of per s as the list of abbreviations says.
import importlib.util
import os

_here = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("k_system_eq3", os.path.join(_here, "..", "k_system_eq3", "model.py"))
_base = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_base)


def run(inputs, settings):
    p = {k: v for k, v in inputs.items() if k != "grid"}
    return _base.simulate(p, inputs["grid"]["x"], inputs["lamN"], settings)
