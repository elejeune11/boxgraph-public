# Variant of ca_system_eq3_eq7: ICa = +gCa* M R (inward for [Ca]i < [Ca]o), and lambdabar_M applied per ms.
import importlib.util
import os

_here = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("ca_system_eq3_eq7", os.path.join(_here, "..", "ca_system_eq3_eq7", "model.py"))
_base = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_base)


def run(inputs, settings):
    p = {k: v for k, v in inputs.items() if k != "grid"}
    return _base.simulate(p, inputs["grid"]["x"], inputs["lamM"], 1.0, settings)
