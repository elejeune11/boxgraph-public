# Fig. 3: I_K = phi * GHK[(V-E_K)]. phi is not printed (the only adjustable parameter of the fit), so it is
# written as 1 mA/cm^2 and the build fits the one constant (prefactor: unknown).
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("clay2008_ghk", Path(__file__).parent.parent / "ghk_normalization" / "model.py")
_ghk = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_ghk)


def run(inputs, settings):
    return {"IK": 1.0 * _ghk.ghk(inputs["V"], inputs["EK"], inputs["kTq"])}


def symbolic():
    import sympy as sp
    V, EK, kTq = sp.symbols("V EK kTq", real=True)
    return {"IK": (V / kTq) * (sp.exp((V - EK) / kTq) - 1) / (sp.exp(V / kTq) - 1)}
