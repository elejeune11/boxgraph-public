# Force at which the Bell unfolding rate equals the Arrhenius refolding rate exactly as printed
# (exponent int dxf dF without kBT, evaluated in pN*nm). Same solver as r3_equilibrium_force_kT.
import os
import importlib.util

_here = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location(
    "_r3eq_kT", os.path.join(_here, "..", "r3_equilibrium_force_kT", "model.py"))
_eq = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_eq)


def run(inputs, settings):
    return {"F_eq": _eq.solve(inputs, False)}
