# Variant of vn_reduced_eq9: the same equations, with lambdabar_N applied per ms.
import importlib.util
import os

_here = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("vn_reduced_eq9", os.path.join(_here, "..", "vn_reduced_eq9", "model.py"))
_base = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_base)


def run(inputs, settings):
    p = {k: v for k, v in inputs.items() if k != "grid"}
    return _base.simulate(p, inputs["grid"]["x"], 1.0, settings)
