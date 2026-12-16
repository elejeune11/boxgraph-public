# Variant of vmn_eq1: the same equations, with lambdabar_M and lambdabar_N applied per ms and the
# leak term gL (V - VL) of Eqs. 3 and 9 in place of the printed gL (VL) of Eq. 1.
import importlib.util
import os

_here = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("vmn_eq1", os.path.join(_here, "..", "vmn_eq1", "model.py"))
_base = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_base)


def run(inputs, settings):
    p = {k: v for k, v in inputs.items() if k != "grid"}
    return _base.simulate(p, inputs["grid"]["x"], 1.0, settings, leak_printed=False)
