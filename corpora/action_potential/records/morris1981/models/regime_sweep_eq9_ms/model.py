# Variant of regime_sweep_eq9: the same sweep, with lambdabar_N applied per ms.
import importlib.util
import os

_here = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("regime_sweep_eq9",
                                               os.path.join(_here, "..", "regime_sweep_eq9", "model.py"))
_base = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_base)


def run(inputs, settings):
    return _base.sweep(inputs, 1.0, settings)
