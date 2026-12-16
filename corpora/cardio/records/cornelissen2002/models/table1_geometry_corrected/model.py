# Variant of table1_geometry with Eq. 2 corrected: eta = eta_plasma {1 + [(...) - 1] x} x, the
# 1.6e-3 prefactor outside the braces as a plasma viscosity in Pa*s. Everything else is the printed
# model's code.
import importlib.util
import math
from pathlib import Path

_spec = importlib.util.spec_from_file_location(
    "cornelissen2002_table1_geometry", Path(__file__).resolve().parent.parent / "table1_geometry" / "model.py")
_t1 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_t1)


def eta_corrected(d, eta_plasma):
    x = (d / (d - 1.1)) ** 2
    es = 6.0 * math.exp(-0.085 * d) + 3.2 - 2.44 * math.exp(-0.06 * d ** 0.645)
    return eta_plasma * (1.0 + (es - 1.0) * x) * x


def run(inputs, settings):
    return _t1.geometry(inputs, lambda d: eta_corrected(d, inputs["eta_plasma"]))
